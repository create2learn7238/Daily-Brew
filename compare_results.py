# compare_results.py
# Compares results_baseline.json vs results_improved.json.
# Uses only Python standard library. Makes no API calls.

import json
import os
import sys


# ── helpers ───────────────────────────────────────────────────────────────────

def load_json(filepath):
    """Load a JSON file, with a clear error if it is missing or unreadable."""
    if not os.path.exists(filepath):
        print(f"ERROR: file not found — {filepath}")
        sys.exit(1)
    # Try UTF-8 first; fall back to cp1252 for files saved on Windows
    for encoding in ("utf-8", "utf-8-sig", "cp1252"):
        try:
            with open(filepath, encoding=encoding) as f:
                return json.load(f)
        except UnicodeDecodeError:
            continue
        except json.JSONDecodeError as e:
            print(f"ERROR: could not parse {filepath} — {e}")
            sys.exit(1)
    print(f"ERROR: could not decode {filepath} with any known encoding.")
    sys.exit(1)


def compute_stats(results, label):
    """Return a dict of summary stats for one results list."""
    n = len(results)
    if n == 0:
        print(f"ERROR: {label} contains no results.")
        sys.exit(1)

    total_in  = sum(r["input_tokens"]  for r in results)
    total_out = sum(r["output_tokens"] for r in results)
    total_lat = sum(r["latency_s"]     for r in results)

    return {
        "label":       label,
        "n":           n,
        "total_in":    total_in,
        "total_out":   total_out,
        "avg_in":      total_in  / n,
        "avg_out":     total_out / n,
        "avg_lat":     total_lat / n,
    }


def pct_change(baseline_val, improved_val):
    """Return the percentage reduction (positive = improved used less)."""
    if baseline_val == 0:
        return 0.0
    return (baseline_val - improved_val) / baseline_val * 100


def bar(pct, width=20):
    """Small ASCII bar to make reduction percentages visual."""
    filled = max(0, min(width, round(abs(pct) / 100 * width)))
    symbol = "▓" if pct >= 0 else "░"
    return f"[{symbol * filled}{' ' * (width - filled)}]"


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    baseline = load_json("results_baseline.json")
    improved = load_json("results_improved.json")

    b = compute_stats(baseline, "Baseline")
    m = compute_stats(improved, "Improved")

    in_red  = pct_change(b["avg_in"],  m["avg_in"])
    out_red = pct_change(b["avg_out"], m["avg_out"])
    lat_red = pct_change(b["avg_lat"], m["avg_lat"])

    # ── print ─────────────────────────────────────────────────────────────────
    W = 62  # total width

    def rule(char="─"):
        print(char * W)

    def row(label, b_val, m_val, fmt="{:.0f}"):
        bv = fmt.format(b_val)
        mv = fmt.format(m_val)
        print(f"  {label:<32}  {bv:>10}  {mv:>10}")

    def reduction_row(label, pct):
        direction = "less" if pct >= 0 else "MORE"
        print(f"  {label:<32}  {bar(pct)}  {abs(pct):>5.1f}% {direction}")

    print()
    rule("═")
    print(f"{'RESULTS COMPARISON':^{W}}")
    rule("═")
    print(f"  {'Metric':<32}  {'Baseline':>10}  {'Improved':>10}")
    rule()

    row("Questions answered",   b["n"],         m["n"],         fmt="{:.0f}")
    rule()
    row("Total input tokens",   b["total_in"],  m["total_in"],  fmt="{:,.0f}")
    row("Total output tokens",  b["total_out"], m["total_out"], fmt="{:,.0f}")
    rule()
    row("Avg input tokens/Q",   b["avg_in"],    m["avg_in"],    fmt="{:.1f}")
    row("Avg output tokens/Q",  b["avg_out"],   m["avg_out"],   fmt="{:.1f}")
    row("Avg latency (s)",      b["avg_lat"],   m["avg_lat"],   fmt="{:.2f}")
    rule()

    print(f"\n  {'Token & Latency Reductions (Improved vs Baseline)'}")
    rule()
    reduction_row("Input token reduction",   in_red)
    reduction_row("Output token reduction",  out_red)
    reduction_row("Latency reduction",       lat_red)
    rule("═")
    print()


if __name__ == "__main__":
    main()
