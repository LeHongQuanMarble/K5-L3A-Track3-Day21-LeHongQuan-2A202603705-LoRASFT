#!/usr/bin/env python3
"""Bonus: micro-sweep rank x learning rate, mỗi lần đổi MỘT thứ so với tâm (r=16, lr=2e-4, alpha=32).

    python tools/sweep.py                 # train + chấm tâm và 4 cấu hình mới, ghi results/sweep/*.json và results/sweep.md
    python tools/sweep.py --eval-one adapters/sweep-r4 results/sweep/r4.json   # (nội bộ) chấm một adapter

Tâm (r=16, lr=2e-4) được train lại cùng máy với 4 cấu hình kia để so sánh công bằng; dòng tham chiếu từ run chính
(Colab GPU, results/adapted-custom-zero.json) giữ ở đầu bảng.
Chấm giống bước 3: cùng dev (data/custom/dev.jsonl), scorer json, k=3, T=0.7, adapted zero-shot.
Mỗi bước train/chấm chạy ở một process riêng để không giữ VRAM.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

BENCH, TRAIN, MODEL, SCORER, K = "data/custom/dev.jsonl", "data/custom/train.jsonl", "Qwen/Qwen3-0.6B", "json", 3
# (tên, r, lr): đổi rank ở lr 2e-4, đổi lr ở r=16; alpha giữ 32 nên alpha/r đổi theo r
CONFIGS = [("tam", 16, 2e-4), ("r4", 4, 2e-4), ("r64", 64, 2e-4), ("lr5e-5", 16, 5e-5), ("lr5e-4", 16, 5e-4)]


def eval_one(adapter: str, out: str):
    from labkit import custom
    from labkit.generate import HFBackend
    bench = custom.Bench(str(ROOT / BENCH), default_scorer=SCORER, threshold=None)
    be = HFBackend(model_id=MODEL, adapter=str(ROOT / adapter))
    r = custom.evaluate(be, bench, bench.items, mode="zero", shots=[], k=K, temperature=0.7, batch_size=16,
                        max_new_tokens=256, label="live")
    r["adapter"] = adapter
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{adapter}: pass^k={r['pass_k']} tok/solved={r['tokens_per_solved']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval-one", nargs=2, metavar=("ADAPTER", "OUT"))
    ap.add_argument("--only", help="chỉ chạy các cấu hình này, ví dụ r4,r64")
    a = ap.parse_args()
    if a.eval_one:
        return eval_one(*a.eval_one)
    py = sys.executable
    rows = []
    centre = json.loads((ROOT / "results" / "adapted-custom-zero.json").read_text(encoding="utf-8"))
    rows.append({"name": "tâm (Colab GPU, run chính)", "r": 16, "lr": 2e-4, "params": 10092544, "train_min": 1.1,
                 "pass_k": centre["pass_k"], "mean_score": centre.get("mean_score"),
                 "tok": centre["tokens_per_solved"], "src": "run chính (không train lại)"})
    for name, r, lr in CONFIGS:
        if a.only and name not in a.only.split(","):
            continue
        ad, out = f"adapters/sweep-{name}", f"results/sweep/{name}.json"
        log = subprocess.run([py, "steps/2_train.py", "--data", TRAIN, "--model", MODEL, "--r", str(r), "--alpha", "32",
                              "--lr", str(lr), "--out", ad], cwd=ROOT, capture_output=True, text=True)
        print(log.stdout[-600:], log.stderr[-600:])
        if log.returncode:
            sys.exit(f"train {name} lỗi")
        m = re.search(r"([\d,]+) trainable params · ([\d.]+) min", log.stdout)
        subprocess.run([py, "tools/sweep.py", "--eval-one", ad, out], cwd=ROOT, check=True)
        res = json.loads((ROOT / out).read_text(encoding="utf-8"))
        rows.append({"name": name, "r": r, "lr": lr, "params": int(m.group(1).replace(",", "")) if m else None,
                     "train_min": float(m.group(2)) if m else None, "pass_k": res["pass_k"],
                     "mean_score": res.get("mean_score"), "tok": res["tokens_per_solved"], "src": "live"})
    md = ["| cấu hình | r | lr | tham số train | train (phút) | pass^k | mean score | tokens/solved |", "|---|---|---|---|---|---|---|---|"]
    for x in rows:
        md.append(f"| {x['name']} | {x['r']} | {x['lr']:g} | {x['params'] or 0:,} | {x['train_min']} | {x['pass_k']:.4f} | "
                  f"{x['mean_score'] if x['mean_score'] is None else format(x['mean_score'], '.4f')} | {x['tok']} |")
    (ROOT / "results" / "sweep.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (ROOT / "results" / "sweep.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
