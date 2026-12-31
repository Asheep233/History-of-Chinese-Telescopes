"""Run the refractor pilot checks offline, without rewriting data or fetching sources."""
import argparse
from pathlib import Path
import subprocess
import sys

TOOLS = Path(__file__).resolve().parent
JOBS = (
    "check", "review_map", "check_cases", "check_180_plots", "check_180_poster", "check_181", "check_catalog_versions", "check_changes", "figure_rights",
    "recompute_a", "verify_a_independent", "thermal_focus", "check_borg", "recompute_b",
    "verify_b_extra", "recompute_d", "recompute_d_extra", "recompute_archive",
    "verify_supplement", "locate_sc", "check_bibliography", "check_figure_sources",
    "check_prices", "verify_visual", "verify_catalog", "check_followup",
    "check_supply", "check_annex", "check_apm", "check_forum_versions", "check_originals", "check_pdf", "check_plates",
    "check_pilots", "check_passages", "check_scopes", "check_screening", "check_editions",
    "check_addenda", "check_catalog_proofs", "check_sky_scale", "check_zwo", "check_vine", "check_supplement",
    "check_readings", "check_claim_notes", "check_candidates", "check_paired", "check_reader", "check_components",
    "check_uses", "check_115", "check_charts", "check_manuals", "check_panels", "check_scopeviews", "check_permissions", "check_withdrawals", "check_captions", "check_atlas", "check_rehearsal",
    "check_cross_focus", "check_field_limits", "check_edition_diff", "check_edition_figures", "check_priority_evidence", "check_copyfit",
    "check_gps_plate", "check_gps_155",
    "check_focus_map", "check_plot_proofs", "check_cross_decisions", "check_credit_targets",
    "check_dispatch", "check_prerequisites", "check_receipt", "check_blind", "check_handoff",
)


def main(verbose):
    for name in JOBS:
        # Isolate per-script number contexts and turn on asserts even when the
        # invoking shell sets PYTHONOPTIMIZE. Only local modules and stdlib.
        cmd = [sys.executable, "-E", "-B", "-X", "utf8", str(TOOLS / (name + ".py"))]
        result = subprocess.run(cmd, cwd=TOOLS.parent, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, encoding="utf-8")
        if verbose or result.returncode:
            print(result.stdout, end="")
        if result.returncode:
            raise SystemExit(f"{name} failed ({result.returncode})")
        summary = [s for s in result.stdout.splitlines() if s.startswith("PASS")]
        print(name, " / ".join(summary) or "completed")
    print(f"PASS {len(JOBS)} offline runs. Source readings and editorial approval are separate.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verbose", action="store_true", help="include calculations and search output")
    main(parser.parse_args().verbose)
