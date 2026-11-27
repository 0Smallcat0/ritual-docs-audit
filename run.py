"""One command: python run.py   -> prints every result and writes outputs/results.json."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ritualaudit import audit, errorfee  # noqa: E402


def compute():
    return {
        "A_worked_examples": audit.worked_examples(),
        "A2_derived_fee_facts": audit.derived_fee_facts(),
        "B_block_time_conflict": audit.block_time_conflict(),
        "C_scheduler": audit.scheduler(),
        "D_escrow": audit.escrow(),
        "E_counts": audit.counts(),
        "F_error_fee": errorfee.simulate(),
    }


def main():
    res = compute()
    out = Path(__file__).resolve().parent / "outputs"
    out.mkdir(exist_ok=True)
    text = json.dumps(res, indent=2, ensure_ascii=False)
    (out / "results.json").write_text(text + "\n", encoding="utf-8", newline="\n")
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
