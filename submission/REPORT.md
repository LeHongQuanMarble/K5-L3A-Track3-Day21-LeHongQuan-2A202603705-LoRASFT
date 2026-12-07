# LAB 21 · Báo cáo (1 trang)

Nhóm: [điền tên thành viên] · Máy: [điền: Colab T4 / GPU / Mac / CPU] · Adapter: [điền: live do nhóm train / recorded của GV]
Đường: [điền: LogiX / tự do: dữ liệu của nhóm, benchmark của nhóm, hay cả hai] · Model: [điền: Qwen3-0.6B hoặc model nhóm chọn]
Repo: [điền tên repo theo SUBMISSION.md] · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: [điền link HF hoặc Drive] · Công cụ AI đã dùng: [điền, hoặc "không"]

## 1 · Mask audit
Chỉ quyết định cuối của mỗi dòng (khối `<tool_call>…</tool_call><|im_end|>`, 37/1194 token ≈ 3.1% ở dòng mẫu) mang loss. System prompt, luật, lời người dùng và tool result bị mask vì đó là context hoặc lời của thế giới; train lên tool result sẽ dạy model tự bịa observation. Mode `everything` tính 100% token nên loãng tín hiệu và dạy sai.

## 2 · Train
Config: [điền r, α, target modules, lr, epochs] · rows: [số] · thời gian: [số] phút.
[viết 1–2 câu: loss nói gì, và vì sao không dùng nó để kết luận]

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = [số])

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | [điền mode] | [số] | [số] |
| adapted | zero | [số] | [số] |
| regression: contract còn lại | base → adapted | [số] → [số] | |

Kết luận: [viết: train có thắng prompt mạnh nhất không, trên contract nào, đổi lại cái gì]

## 4 · Export
| file | MB | pass^k |
|---|---|---|
| trước export (HF) | — | [số] |
| [điền file] | [số] | [số] |

[viết 1–2 câu: export có làm mất gì không? template có nằm trong GGUF không?]

## 5 · Điều chúng tôi chưa chắc
[viết: giới hạn của phép đo: số task, k, một seed, máy khác nhau …]
