# LAB 21 · Báo cáo (1 trang)

Nhóm: Lê Hồng Quân (2A202603705, nhóm 1 người) · Máy: Colab T4 · Adapter: live do nhóm train
Đường: tự do (dữ liệu và benchmark của nhóm) · Model: Qwen3-0.6B
Repo: K5-L3A-Track3-Day21-LeHongQuan-2A202603705-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://drive.google.com/drive/folders/1FgwHS9GUACoc3JjovL5iFuk1wLPLcFYD?usp=drive_link · Công cụ AI đã dùng: Claude Code

## 1 · Mask audit
Chỉ quyết định cuối của mỗi dòng (khối `<tool_call>…</tool_call><|im_end|>`, 37/1194 token ≈ 3.1% ở dòng mẫu) mang loss. System prompt, luật, lời người dùng và tool result bị mask vì đó là context hoặc lời của thế giới; train lên tool result sẽ dạy model tự bịa observation. Mode `everything` tính 100% token nên loãng tín hiệu và dạy sai. Trên dữ liệu đơn hàng của nhóm (mask `last`), chỉ JSON trả lời và `<|im_end|>` mang loss: 7.863/25.493 token = 30,8%; tin nhắn khách và system prompt là context.

## 2 · Train
Config: r=16, α=32, all-linear, lr 2e-4, 1 epoch · rows: 210 · thời gian: 1,1 phút (62,7 giây, 27 bước, 10,09 triệu tham số train = 1,67%).
Loss giảm từ 0,218 (bước 5) xuống 0,0001 (bước 25), cho thấy model đang khớp dữ liệu train, nhưng không cho biết nó giải được task mới, nên kết luận chỉ dựa vào pass^k trên dev đã tách theo group.

## 3 · Base vs adapted trên cùng benchmark item IDs (k = 3)

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few (4 shot) | 0.87 | 432 |
| adapted | zero | 0.93 | 129 |
| regression: LogiX SQL | base → adapted | 0.13 → 0.00 | |

Base zero-shot chỉ đạt 0.03 nên baseline mạnh nhất là few-shot (0.87). Kết luận: trên 30 item dev, adapted đạt 0.93 so với 0.87 của base few-shot (hơn 2 item) và dùng khoảng 3,3 lần ít token hơn cho mỗi lần giải đúng (129 so với 432), vì không cần ví dụ trong prompt. Đổi lại, trên SQL (thứ không được train), pass^k tụt từ 0.13 xuống 0.00: adapter làm model quên khả năng cũ, dù mức xuất phát của base cũng rất thấp.

## 4 · Export
| file | MB | pass^k |
|---|---|---|
| trước export (HF) | — | 0.93 |
| custom-f16.gguf | 1198.2 | 0.93 |
| custom-Q8_0.gguf | 639.4 | 0.93 |
| custom-Q4_K_M.gguf | 396.7 | 0.93 |

Export không làm mất pass^k ở cả ba mức nén (pass^1 còn nhỉnh lên 0,944–0,956 so với 0,933 ở HF, trong khoảng nhiễu của 30 item). Chat template nằm trong GGUF (`template_in_gguf: true`) và cùng task IDs được chấm lại.

## Bonus · micro-sweep rank × learning rate
Mỗi lần đổi một thứ so với tâm (r=16, lr=2e-4); α giữ 32 nên α/r đổi theo r. Cùng 30 item dev, scorer json, k=3, T=0.7, adapted zero-shot (`tools/sweep.py`, kết quả ở `results/sweep/`, `results/sweep.md`). Chạy trên CPU local (train 5,5–6,1 phút mỗi cấu hình, nên không so được thời gian với 1,1 phút của run chính trên Colab GPU).

| cấu hình | r | lr | tham số train | pass^k | pass^1 | tokens/solved |
|---|---|---|---|---|---|---|
| tâm, Colab GPU (run chính) | 16 | 2e-4 | 10,09 triệu | 0.93 | 0.93 | 129 |
| tâm, train lại trên CPU | 16 | 2e-4 | 10,09 triệu | 0.93 | 0.93 | 129 |
| r4 | 4 | 2e-4 | 2,52 triệu | 0.93 | 0.93 | 129 |
| r64 | 64 | 2e-4 | 40,37 triệu | 0.93 | 0.96 | 126 |
| lr 5e-5 | 16 | 5e-5 | 10,09 triệu | 0.90 | 0.94 | 127 |
| lr 5e-4 | 16 | 5e-4 | 10,09 triệu | 0.93 | 0.96 | 126 |

Đọc kết quả: train lại tâm trên CPU ra đúng 0.93 / 129 như Colab nên phép đo lặp lại được. Trên bài đơn giản này, rank 4 (2,5 triệu tham số) đã đạt pass^k bằng rank 16 và 64; chỉ lr 5e-5 thấp hơn ở pass^k (0.90, hụt 1 item) dù pass^1 vẫn 0.94; có thể do 1 epoch (27 bước) với lr nhỏ học chưa đủ, nhưng nhóm chưa kiểm chứng điều này. Các chênh lệch rất nhỏ: một item dev là 0,033 pass^k và một lượt chấm là 0,011 pass^1, tương ứng 1 item và 1–2 lượt. Chỉ có một seed, nên nhóm không kết luận r64 hay lr 5e-4 tốt hơn tâm, chỉ kết luận không cần rank lớn hay lr lớn cho bài này.

## 5 · Điều chúng tôi chưa chắc
- Chỉ 30 item dev và k = 3, một seed: khác biệt 0.87 so với 0.93 là 2 item, chưa đủ để nói chắc adapter hơn base.
- Dữ liệu và benchmark cùng sinh từ một bộ mẫu câu tổng hợp; tách theo group chỉ đảm bảo không trùng mẫu, còn tin nhắn thật sẽ khác nhiều.
- Regression SQL chỉ đo 30 item với điểm gốc 0.13 nên mức giảm cũng nhỏ về số tuyệt đối; chưa kiểm tra bằng cách train lại với dữ liệu trộn.
