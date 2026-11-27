# PointPillars 3D Nuclio Function (Day 14 Bonus — Hướng 2)

Function serverless chạy `PointPillars` (CPU, PyTorch thuần từ `vf_pp/`) bên trong CVAT qua Nuclio cho task 3D.

## 1. Chuẩn bị file trước khi deploy

Từ gốc repo (sau khi đã chạy `python scripts/setup_pp.py`):

- Thư mục này chứa `function.yaml`, `main.py`, bản sao `vf_pp/`, và `third_party/PointPillars/` (gồm `pointpillars/__init__.py`, `pointpillars/model/*`, `pretrained/epoch_160.pth`; thư mục `third_party/` được `.gitignore` bỏ qua khi commit).

## 2. Deploy vào Nuclio (`project: cvat`)

```bash
nuctl deploy --project-name cvat \
  --path ./bonus/pp-cvat-function \
  --file ./bonus/pp-cvat-function/function.yaml \
  --platform local \
  --env CVAT_FUNCTIONS_REDIS_HOST=cvat_redis_ondisk \
  --env CVAT_FUNCTIONS_REDIS_PORT=6666 \
  --platform-config '{"attributes": {"network": "cvat_cvat"}}'
```

## 3. Gọi suy luận cho task 3D qua API

```bash
curl -u <user>:<pass> -H "Content-Type: application/json" \
  -X POST http://localhost:8080/api/lambda/requests \
  -d '{"function": "pp-2a202604038", "task": <task_id>, "threshold": 0.1, "cleanup": true}'
```
