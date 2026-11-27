# Báo cáo Day 14 — Nguyen Quoc Hung — 2A202604038

- Mã học viên dùng với `--student`: `2A202604038`
- `seed_tag` trong `frames_A.txt`: `82ac3100fd`

## 1. Dự đoán trước sweep (bước 5b)

Ghi **trước** khi chạy `scripts/pp_sweep.py`, rồi commit và push ngay (lịch sử commit là bằng chứng thời điểm viết). Không sửa phần này sau khi có kết quả.

- Tham số tôi nghĩ giảm công sửa nhiều nhất: score_thr (có thể nêu thêm dự đoán nên tăng lên mức vừa phải như 0.3 hoặc 0.4, thay vì đẩy quá cao lên 0.5, hoặc nhận xét thêm về min_points ít hiệu quả).
- Lý do (kết hợp BEV + số đo):
Ở cấu hình gốc (score_thr=0.1, min_points=0), model sinh tới 123 box nhưng chỉ có 23 vật thật → box thừa rất nhiều (106 box xóa, chiếm 31.8/39.8 tổng chi phí), chủ yếu do model gán nhầm vào hàng cây, bụi rậm, dải phân cách hai bên đường.
Tăng score_thr sẽ cắt mạnh lượng box nhiễu độ tin cậy thấp này nên giảm được nhiều thao tác xóa.
min_points (tới 10) ít giúp giảm nhiễu vì cây cối/bụi rậm vẫn có nhiều điểm LiDAR; đồng thời không nên đặt score_thr quá cao vì đánh đổi mất 1 box thật (+1.0) đắt hơn nhiều so với giữ lại 1 box thừa (+0.3).

## 2. Tập A: sửa tay và tune

| Cấu hình | Xóa | Thêm | Sửa | Chi phí |
|---|---:|---:|---:|---:|
| Gốc | 106 | 6 | 4 | 39.8 |
| `best_config.json` | 15 | 9 | 3 | 15.0 |

- Tham số đã đổi trong `best_config.json`: `score_thr: 0.1 -> 0.5` (giữ `min_points: 0`; ở `score_thr=0.5`, các mức `min_points=0, 5, 10` đều cho cùng kết quả `xóa 15, thêm 9, sửa 3`, chi phí `15.0`).
- Kết quả leave-one-out (dán các dòng `scripts/pp_sweep.py` in ra):
  ```text
  s02f46: cấu hình chọn {'score_thr': '0.5', 'min_points': '0'} → 5.0 (tốt nhất có thể 5.0)
  s03f32: cấu hình chọn {'score_thr': '0.5', 'min_points': '0'} → 4.4 (tốt nhất có thể 4.4)
  s05f34: cấu hình chọn {'score_thr': '0.5', 'min_points': '0'} → 5.6 (tốt nhất có thể 5.6)
  ```
- Cấu hình có ổn định trên từng frame không? Vì sao tôi vẫn chọn (hoặc không chọn) nó: 
    - Cấu hình score_thr=0.5, min_points=0 ổn định trên cả 3 frame tập A: cả 3 lượt leave-one-out đều chọn đúng cấu hình này và đạt đúng bằng chi phí oracle (5.0, 4.4, 5.6). Ở mức score_thr=0.5, thay đổi min_points (0, 5, 10) không làm đổi kết quả (15.0). Tôi vẫn chọn best_config.json này để pre-label tập B vì cắt mạnh hộp thừa mà chưa thấy dấu hiệu overfit trong leave-one-out, nhưng vẫn lưu ý giới hạn chỉ mới tune trên 3 frame nên sang tập B cần rà kỹ các vật thể bị sót.

## 3. Trước/sau (bước 8)

![so sánh](../../d14_2A202604038/compare/s03f32.jpg)

- `scripts/pp_compare.py` báo giảm 62% công sửa trên tập A (`39.8` xuống `15.0`).
- Dự đoán ở mục 1 đúng hay sai? Giải thích bằng số box xóa/thêm/sửa: 
    - Dự đoán ở Mục 1 đúng về xu hướng chính nhưng lệch nhẹ ở mức ngưỡng score_thr:

        -   Đúng: score_thr đúng là tham số giảm công sửa mạnh nhất khi cắt được 91 hộp thừa trên tổng 106 hộp (xóa: 106 → 15, tiết kiệm 27.3 điểm), còn min_points gần như không giúp giảm thêm (39.8 → 38.6 ở score_thr=0.1, và không đổi 15.0 ở score_thr=0.5).
        - Lệch nhẹ: Mục 1 dự đoán nên dừng ở 0.3–0.4 vì sợ lên 0.5 sẽ sót nhiều vật thật (+1.0/hộp). Thực tế trên tập A, khi tăng lên 0.5 chỉ phát sinh thêm 3 hộp bị sót (thêm: 6 → 9, +3.0 điểm) và hộp cần sửa giảm 4 → 3 (-0.5 điểm) — ví dụ trên ảnh s03f32.jpg, mất thêm 1 hộp ở xa khiến thêm tăng 2 → 3 và sửa giảm 2 → 1, nhưng bù lại cắt được 35 hộp đỏ thừa hai bên đường (38 → 3), nên tổng chi phí vẫn giảm tới 62% (39.8 → 15.0).

## 4. Tập B

Số đo từ `scripts/pp_prelabel.py --frames d14_2A202604038/frames_B.txt --config d14_2A202604038/best_config.json --gt d14_2A202604038/ref_B.json`:

| Xóa | Thêm | Sửa | Chi phí |
|---:|---:|---:|---:|
| 36 | 25 | 15 | 43.3 |

- Loại box tốn công sửa nhất ở tập B: 
    - Tốn công nhất là nhóm hộp bị sót phải Thêm (25 box → 25.0 / 43.3, chiếm ~58% tổng chi phí), gồm: Truck (7), Bus (2), Car (6), Pedestrian (5), Cyclist (5). Nguyên nhân chính là model KITTI không có lớp Truck/Bus, nhận diện yếu Pedestrian/Cyclist, và ngưỡng score_thr=0.5 làm lọc mất một số xe ở xa hoặc bị che.
    - Ngoài ra có 36 hộp thừa phải Xóa (19 Car, 17 Cyclist → 10.8 điểm) và 15 hộp phải Sửa (11 Car→Car, 2 Pedestrian→Pedestrian, 1 Car→Truck, 1 Cyclist→Cyclist → 7.5 điểm).

## 5. Giới hạn

- Nêu ít nhất 2 giới hạn (ví dụ: chỉ 3 frame tune; model KITTI không có Truck/Bus; chi phí là công thức, chưa phải thời gian sửa thật): 
    - Chỉ tune trên 3 frame tập A: mẫu nhỏ nên score_thr=0.5 tối ưu cho 3 frame A nhưng khi sang 12 frame tập B lại gây sót tới 25 vật (25.0 điểm phải thêm tay).
    - Model KITTI lệch miền dữ liệu: trọng số KITTI chỉ có 3 lớp (Car, Cyclist, Pedestrian) và góc nhìn phía trước nên không nhận biết Truck/Bus (phải tự thêm hoặc đổi lớp) và hay bỏ sót người đi bộ/xe hai bánh trên VF LiDAR.
    - Công thức chi phí chưa phản ánh đầy đủ công sửa thật: 0.3·xóa + 1.0·thêm + 0.5·sửa chỉ tính trong 50 m và kiểm yaw theo chu kỳ π (chưa tính công xoay lại đầu xe 180° và thời gian căn 3 mặt Top/Side/Front).

## 6. Bonus — Hướng 2: Chạy PointPillars bên trong CVAT (tùy chọn)

- Thư mục function Nuclio: [`bonus/pp-cvat-function/`](../../bonus/pp-cvat-function/) (gồm `function.yaml`, `main.py`, bản sao `vf_pp/`, và `README.md`; mã nguồn + trọng số `third_party/` được `.gitignore` bỏ qua).
- Triển khai trên Nuclio cục bộ (`project: cvat`, function `pp-2a202604038`, mạng `cvat_cvat`, đọc trường `x y z rgb` từ PCD binary và đảo ngược xấp xỉ hàm nén log `vf_common.intensity_gray`).
- Gọi suy luận tự động qua API `POST /api/lambda/requests` (`{"function": "pp-2a202604038", "task": 40, "threshold": 0.1, "cleanup": true}`) trên task test riêng `D14-2A202604038-BONUS` (Task `#40`, Job `#37`, 3 frame tập A), đọc kết quả qua `GET /api/jobs/37/annotations` và đối chiếu với `d14_2A202604038/pred_A.json` (tâm cách nhau `<= 0,5 m`, cùng nhãn):

| Frame | Box CVAT (`pp-2a202604038`) | Box offline (`pred_A.json`) | Trùng tâm ≤ 0,5 m | Ghi chú |
|---|---:|---:|---:|---|
| `s02f46` | 37 | 41 | 35 | Lệch nhỏ do intensity khôi phục từ RGB 8-bit trong PCD chỉ là xấp xỉ |
| `s03f32` | 42 | 42 | 40 | Hai box sát ngưỡng điểm tin cậy `0.1` lệch vị trí/nhãn nhẹ |
| `s05f34` | 41 | 40 | 37 | Có khác biệt nhẹ quanh ngưỡng `0.1` do lượng tử hóa intensity |
| **Tổng** | **120** | **123** | **112** | Thời gian chạy trên CVAT: `16.4 s` (`status: finished`, `100%`) |

- Ghi chú trung thực: pipeline chạy trong CVAT cho kết quả gần với `pred_A.json` offline (`112/120` box CVAT trùng tâm `<= 0,5 m` với `123` box offline) nhưng không khớp 100% do cường độ LiDAR truyền sang Nuclio đã bị nén log sang kênh xám 8-bit (`40..255`) trong file `.pcd`.

