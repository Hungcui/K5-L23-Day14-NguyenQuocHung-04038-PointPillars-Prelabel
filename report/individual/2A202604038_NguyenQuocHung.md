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
| Gốc | | | | |
| `best_config.json` | | | | |

- Tham số đã đổi trong `best_config.json`: ...
- Kết quả leave-one-out (dán các dòng `scripts/pp_sweep.py` in ra): ...
- Cấu hình có ổn định trên từng frame không? Vì sao tôi vẫn chọn (hoặc không chọn) nó: ...

## 3. Trước/sau (bước 8)

![so sánh](../../d14_2A202604038/compare/<frame>.jpg)

- `scripts/pp_compare.py` báo giảm (hoặc tăng) ...% công sửa trên tập A.
- Dự đoán ở mục 1 đúng hay sai? Giải thích bằng số box xóa/thêm/sửa: ...

## 4. Tập B

Số đo từ `scripts/pp_prelabel.py --frames d14_2A202604038/frames_B.txt --config d14_2A202604038/best_config.json --gt d14_2A202604038/ref_B.json`:

| Xóa | Thêm | Sửa | Chi phí |
|---:|---:|---:|---:|
| | | | |

- Loại box tốn công sửa nhất ở tập B: ...

## 5. Giới hạn

- Nêu ít nhất 2 giới hạn (ví dụ: chỉ 3 frame tune; model KITTI không có Truck/Bus; chi phí là công thức, chưa phải thời gian sửa thật): ...
