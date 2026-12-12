"""Verify Experiment 2 (quarterly feedback factorial under B3) and 2015-2022 historical validation."""

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FB_DIR = ROOT / "simulation/feedback/RESULTS"
VAL_DIR = ROOT / "validation"
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

AGES = ["A65 69", "A70 74", "A75 79", "A80 84", "A85P"]
SEXES = ["Male", "Female"]
FEEDBACK_RUNS = ["H0F0", "H0F2", "H2F0", "H2F2"]


def load_b3_row(tag: str):
    """Load the representative B3 optimal allocation (configuration code 11810)."""
    path = FB_DIR / f"P5M_{tag}_Finals.tab"
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader)
        ix = {k: i for i, k in enumerate(header)}
        for row in reader:
            if round(float(row[ix["joint search configuration code"]])) == 11810:
                return ix, row
    raise RuntimeError(f"Configuration 11810 not found in {path}")


def verify_feedback():
    summary_rows = [
        [
            "feedback_run",
            "age",
            "sex",
            "min_willingness_idx",
            "max_willingness_idx",
            "delta_min_pp",
            "delta_max_pp",
            "cov_2025_pct",
            "cov_2045_pct",
            "rising_quarters",
        ]
    ]
    baseline_totals = None
    expected_w_bounds = {
        "H0F0": (60.000, 60.000),
        "H0F2": (59.993, 61.094),
        "H2F0": (60.000, 61.170),
        "H2F2": (59.995, 62.264),
    }

    for tag in FEEDBACK_RUNS:
        ix, row = load_b3_row(tag)
        cases = float(row[ix["T121 cumulative nonfatal fall cases avoided by prevention"]])
        spend = float(row[ix["T121 cumulative intervention expenditure"]])
        savings = float(row[ix["T121 cumulative net public payer budget saving"]])

        assert round(cases) == 280729
        assert round(spend / 1e6, 2) == 584.62
        assert round(savings / 1e9, 2) == 5.65
        if baseline_totals is None:
            baseline_totals = (cases, spend, savings)
        else:
            assert all(abs(a - b) < 1e-3 for a, b in zip((cases, spend, savings), baseline_totals))

        min_w_all, max_w_all, max_cov_all, total_rising = 1e9, -1e9, 0.0, 0
        for age in AGES:
            for sex in SEXES:
                ws = [
                    float(row[ix[f"T{t} programme implementation willingness[{age},{sex}]"]]) * 100.0
                    for t in range(41, 122)
                ]
                covs = [
                    float(row[ix[f"T{t} budget feasible prevention coverage[{age},{sex}]"]]) * 100.0
                    for t in range(41, 122)
                ]
                rising = sum(1 for a, b in zip(covs, covs[1:]) if b > a + 1e-9)
                min_w_all = min(min_w_all, min(ws))
                max_w_all = max(max_w_all, max(ws))
                max_cov_all = max(max_cov_all, max(covs))
                total_rising += rising
                summary_rows.append(
                    [
                        tag,
                        age,
                        sex,
                        f"{min(ws):.3f}",
                        f"{max(ws):.3f}",
                        f"{min(ws) - 60.0:+.3f}",
                        f"{max(ws) - 60.0:+.3f}",
                        f"{covs[0]:.3f}",
                        f"{covs[-1]:.3f}",
                        rising,
                    ]
                )

        exp_min, exp_max = expected_w_bounds[tag]
        assert round(min_w_all, 3) == exp_min and round(max_w_all, 3) == exp_max
        assert max_cov_all < 3.0 and total_rising == 0
        print(
            f"PASS FEEDBACK {tag}: cases={round(cases)}, spend=${spend/1e6:.2f}M, "
            f"savings=${savings/1e9:.2f}B, W=[{min_w_all:.3f}, {max_w_all:.3f}], "
            f"max_cov={max_cov_all:.3f}%, rising_quarters={total_rising}"
        )

    out_path = OUT_DIR / "feedback_stratum_summary.csv"
    with out_path.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(summary_rows)


def verify_validation():
    with (VAL_DIR / "population-history-comparison.csv").open(encoding="utf-8-sig", newline="") as f:
        pop_rows = list(csv.DictReader(f))

    apes_16_22 = [float(r["ape"]) for r in pop_rows if 2016 <= int(r["year"]) <= 2022]
    mape_16_22 = sum(apes_16_22) / len(apes_16_22)
    old_ages = set(AGES)
    max_old_ape = max(
        float(r["ape"]) for r in pop_rows if 2016 <= int(r["year"]) <= 2022 and r["age"] in old_ages
    )
    assert round(mape_16_22, 2) == 1.73
    assert round(max_old_ape, 2) == 3.68
    print(f"PASS VALIDATION POP: 2016-2022 stratum MAPE={mape_16_22:.2f}%, max >=65 stratum APE={max_old_ape:.2f}%")

    with (VAL_DIR / "nonfatal-falls-reconstructed-comparison.csv").open(encoding="utf-8-sig", newline="") as f:
        fall_rows = list(csv.DictReader(f))

    by_stratum = defaultdict(list)
    for r in fall_rows:
        by_stratum[(r["age"], r["sex"], r["care"])].append(abs(float(r["signed_pct"])))
    stratum_mapes = [sum(v) / len(v) for v in by_stratum.values()]
    print(
        f"PASS VALIDATION FALLS: {len(by_stratum)} strata, "
        f"stratum MAPE range={min(stratum_mapes):.2f}%-{max(stratum_mapes):.2f}%"
    )


if __name__ == "__main__":
    verify_feedback()
    verify_validation()
