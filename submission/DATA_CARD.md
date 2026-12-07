# Data card · chỉ cho đường tự do

## Dữ liệu train
- Nguồn: dữ liệu tổng hợp bằng mẫu câu, sinh từ `examples/free/make_orders.py` (seed 21, 240 dòng): tin nhắn đặt hàng tiếng Việt → một JSON `{san_pham, so_luong, tinh, giao_nhanh}`.
- License, quyền dùng: không có khách hàng, cửa hàng hay địa chỉ thật; toàn bộ do script của lab sinh ra nên được dùng tự do cho bài lab này.
- Số example → số row: 210 → 210 · token p50 / p95: 121 / 127 · share được tính loss: 30,8% (mask `last`: chỉ JSON trả lời và `<|im_end|>`).
- Đã làm sạch gì, bỏ gì, vì sao: không bỏ dòng nào (skipped = 0). Chia train/dev theo `group` (mẫu câu) với 210/30 để các cách diễn đạt của cùng một mẫu không rơi vào cả hai phía.

## Benchmark
- Đo cái gì, vì sao quan trọng với nhóm: model có trích đúng cả bốn trường của đơn hàng thành JSON hợp lệ hay không, vì đầu ra sai định dạng thì hệ thống phía sau không đọc được.
- Nguồn và số item: `data/custom/dev.jsonl`, 30 item (tách từ cùng bộ dữ liệu tổng hợp) · scorer: `json` (so khớp từng trường của JSON) · ngưỡng PASS: 1 (đúng toàn bộ).
- Vì sao benchmark là held-out: tách theo group là mẫu câu. Overlap exact / near / group = 0 / 0 / 0 (đo bằng bước 1 và bước 3).
- Scorer có thể sai ở đâu (đúng mà bị chấm sai, sai mà vẫn qua): chấm đúng theo từng trường nên một cách viết khác nhưng đúng nghĩa, như "Sài Gòn" thay vì "TP.HCM", bị chấm sai. Ngược lại, vì dev sinh từ cùng bộ mẫu câu với train nên điểm cao chưa chứng minh model xử lý được tin nhắn đặt hàng thật, vốn lộn xộn hơn.

## Regression
- Đo thứ gì không được train: LogiX SQL (contract `sql`), cùng prompt few-shot cho base và adapted. Kết quả pass^k base 0,13 → adapted 0,00.
