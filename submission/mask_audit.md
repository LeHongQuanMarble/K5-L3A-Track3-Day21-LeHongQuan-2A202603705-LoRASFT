# Mask audit · A-0002 · decision 3/4

Người dùng: Lo lx-0260 bi tre, doi sang xe khac phu hop giup toi.

## Phần được tính loss (37 / 1194 token)

```text
<tool_call>
{"name": "assign_vehicle", "arguments": {"shipment_id": "LX-0260", "vehicle_id": "XL-89"}}
</tool_call><|im_end|>
```

## Phần bị loại khỏi loss (trích)

```text
"customer_id": "C-002", "origin_hub": "CT1", "dest_city": "Cần Thơ", "status": "in_transit", "cold_chain": 0, "weight_kg": 1800, "promised_date": "2027-03-13", "vehicle_id": "XL-90"}
</tool_response><|im_end|>
<|im_start|>assistant
<tool_call>
{"name": "find_vehicles", "arguments": {"hub": "CT1", "vehicle_type": "truck", "min_capacity_kg": 1800}}
</tool_call><|im_end|>
<|im_start|>user
<tool_response>
[{"vehicle_id": "XL-89", "type": "truck", "capacity_kg": 3000}, {"vehicle_id": "XL-87", "type": "truck", "capacity_kg": 5000}]
</tool_response><|im_end|>
<|im_start|>assistant
<think>

</think>


```

| Kiểm tra | Kết quả |
|---|---|
| Tool result có bị tính loss không | False |
| Prompt lúc inference là prefix của text training | True |
| Số token supervised theo mode | {'decision': 37, 'all-assistant': 106, 'everything': 1194} |
| Render cả trajectory: số lượt có prefix đúng | 1/4 |

## Nhận xét của bạn

Ở mode mặc định `decision`, chỉ 37/1194 token (3.1%) mang loss: đúng khối `<tool_call>…</tool_call><|im_end|>` của quyết định cuối. System prompt, luật vận hành, tin nhắn người dùng và mọi tool result nằm trong phần xám (context). Tool result không được tính loss vì đó là lời của thế giới (kết quả chạy tool thật), không phải hành vi cần dạy; nếu train lên nó, model học cách tự bịa observation thay vì gọi tool và chờ kết quả. Mode `everything` tính loss 100% token, kể cả system prompt và tool result, nên gradient bị chia cho phần chữ không phải quyết định và model bị dạy sinh ra cả luật lẫn observation. Mode `all-assistant` (106 token) nằm giữa hai mode kia. Kiểm tra `assert` xác nhận prompt lúc inference là prefix của text lúc train. Với cả trajectory, chỉ 1/4 lượt có prefix đúng, đó là lý do dữ liệu được tách thành mỗi quyết định một dòng.
