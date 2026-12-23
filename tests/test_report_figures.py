"""REPORT.md quotes every figure scripts/report_figures.py computes."""

import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIGURES = runpy.run_path(str(ROOT / "scripts/report_figures.py"))["figures"]()


@pytest.mark.parametrize(
    "label, value",
    [(label, value) for label, values in FIGURES.items() for value in values],
)
def test_report_quotes_figure(label, value):
    assert value in (ROOT / "REPORT.md").read_text(), label
