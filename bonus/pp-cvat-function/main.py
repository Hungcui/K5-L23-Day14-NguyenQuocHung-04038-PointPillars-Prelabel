"""Nuclio serverless detector running PointPillars 3D inside CVAT."""

from __future__ import annotations

import base64
import json
import math

import numpy as np

from vf_pp.core import VF_NAMES, Config, Detector


def parse_pcd(raw_bytes: bytes) -> np.ndarray:
    """Decode binary PCD (x y z [rgb]) and approximately invert vf_common.intensity_gray."""
    marker = b"DATA binary\n"
    idx = raw_bytes.find(marker)
    if idx == -1:
        marker = b"DATA binary\r\n"
        idx = raw_bytes.find(marker)
        if idx == -1:
            raise ValueError("Unsupported PCD format (expected DATA binary)")
    hdr_end = idx + len(marker)
    header = raw_bytes[:hdr_end].decode("ascii", errors="ignore")
    n_pts = 0
    fields: list[str] = []
    for line in header.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "POINTS":
            n_pts = int(parts[1])
        elif parts[0] == "FIELDS":
            fields = parts[1:]
    stride = len(fields) * 4
    body = raw_bytes[hdr_end : hdr_end + n_pts * stride]
    arr = np.frombuffer(body, dtype=np.uint8).reshape(n_pts, stride)
    out = np.zeros((n_pts, 4), dtype=np.float32)
    out[:, :3] = arr[:, :12].view(np.float32).reshape(n_pts, 3)
    if "rgb" in fields:
        rgb_off = fields.index("rgb") * 4
        g = arr[:, rgb_off].astype(np.float32)
        norm = np.clip((g - 40.0) / 215.0, 0.0, 1.0)
        out[:, 3] = np.expm1(norm * math.log1p(50.0))
    return out


def init_context(context) -> None:
    context.logger.info("Loading PointPillars CPU model...")
    context.user_data.detector = Detector(Config(score_thr=0.1))
    context.logger.info("PointPillars model ready.")


def handler(context, event):
    body = event.body if isinstance(event.body, dict) else json.loads(event.body)
    threshold = float(body.get("threshold", 0.5))
    points = parse_pcd(base64.b64decode(body["image"]))
    det: Detector = context.user_data.detector
    det.set_config(Config(score_thr=threshold))
    boxes = det.detect(points)
    results = [
        {
            "type": "cuboid",
            "label": VF_NAMES[b["label"]],
            "confidence": f"{b['score']:.4f}",
            "points": [
                float(b["x"]),
                float(b["y"]),
                float(b["z"]),
                0.0,
                0.0,
                float(b["yaw"]),
                float(b["length"]),
                float(b["width"]),
                float(b["height"]),
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
            ],
        }
        for b in boxes
    ]
    return context.Response(
        body=json.dumps(results),
        content_type="application/json",
        status_code=200,
    )
