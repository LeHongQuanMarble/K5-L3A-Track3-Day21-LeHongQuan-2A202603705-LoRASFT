# Kết quả bước 3 · đường tự do

| run | contract | mode | pass^1 | pass^k | format | prompt tok/call | tok/solved | label |
|---|---|---|---|---|---|---|---|---|
| base-custom-zero | custom | zero | 0.13 | 0.03 | — | 83 | 963 | live |
| base-custom-few | custom | few | 0.89 | 0.87 | — | 347 | 432 | live |
| base-sql-few | sql | few | 0.23 | 0.13 | 0.69 | 471 | 2216 | live |
| adapted-custom-zero | custom | zero | 0.93 | 0.93 | — | 83 | 129 | live |
| adapted-sql-few | sql | few | 0.00 | 0.00 | 0.00 | 471 | — | live |

```json
{
 "track": "free",
 "trained_contract": "custom",
 "bench": "data/custom/dev.jsonl",
 "data": "data/custom/train.jsonl",
 "model": "Qwen/Qwen3-0.6B",
 "best_base_prompt": "few",
 "k": 3,
 "n_items": 30,
 "shots": 4,
 "pass_k": {
  "base_best": 0.8667,
  "adapted": 0.9333
 },
 "mean_score": {
  "base_best": 0.8889,
  "adapted": 0.9333
 },
 "tokens_per_solved": {
  "base_best": 432,
  "adapted": 129
 },
 "regression": {
  "contract": "sql",
  "base": 0.1333,
  "adapted": 0.0,
  "delta": -0.1333
 },
 "overlap": {
  "items": 30,
  "exact": 0,
  "near": 0,
  "same_group": 0,
  "examples": []
 }
}
```
