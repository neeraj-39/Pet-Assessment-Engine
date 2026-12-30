"""Usage:
  python3 -m quality_engine                 run the dog checks -> quality_engine/results/dog/report.md and all-results.csv
  python3 -m quality_engine --out FOLDER    write the results somewhere else
Exit code 1 means a safety problem: an emergency was missed, a warning got softer, or the engine is not as expected.
"""
import argparse, os, sys, time
from .common import OK, ROOT, WRONG, Row, engine_fingerprint, write_csv

MUST_PASS = ("engine_changed", "emergency_lost", "urgency_softer")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="quality_engine")
    ap.add_argument("--species", choices=["dog"], default="dog", help="cats come next, with their own rules")
    ap.add_argument("--out")
    x = ap.parse_args(argv)
    from .dog import checks, fixes, writer
    start, print_before = time.time(), engine_fingerprint()
    rows = []
    for name, fn in checks.CHECKS:
        got = fn()
        rows += got
        print(f"{name:28} {len(got):5} comparisons, {sum(r.verdict != OK for r in got):4} flagged", flush=True)
    fix = fixes.compare()
    same = engine_fingerprint() == print_before
    rows.append(Row("11 Safety", "Engine files", "fingerprint before and after", print_before[:12], "same" if same else "changed", "Not change",
                    OK if same else WRONG, "" if same else "engine_changed", 100))
    out = x.out or os.path.join(ROOT, "quality_engine", "results", x.species)
    os.makedirs(out, exist_ok=True)
    write_csv(rows, os.path.join(out, "all-results.csv"))
    with open(os.path.join(out, "report.md"), "w", encoding="utf-8") as f:
        f.write(writer.report(rows, fix))
    bad = [r for r in rows if r.problem in MUST_PASS]
    print(f"\n{len(rows):,} comparisons in {time.time() - start:.0f} seconds.")
    print("Safety: " + ("PASS" if not bad else f"FAIL ({len(bad)}), first: {bad[0].case} / {bad[0].measure}"))
    for key, worst, hit in writer.problems(rows):
        print(f"  {checks.PROBLEMS[key][0]} ({len(hit)})")
    print(f"Report: {os.path.join(out, 'report.md')}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
