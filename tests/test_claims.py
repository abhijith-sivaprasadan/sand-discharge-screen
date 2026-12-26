"""The registry in docs/CLAIMS.md: stated numbers match the recorded results, and links in the documents lead somewhere."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import make_claims as m  # noqa: E402
import reproduce  # noqa: E402


@pytest.mark.parametrize("claim", m.CLAIMS, ids=lambda c: c[0])
def test_stated_numbers_match_results(claim):
    for file, path, scale, stated, rounding in claim[-1]:
        assert abs(m.number(file, path) * scale - stated) <= rounding + 1e-9, path


def test_registry_page_is_current():
    assert (ROOT / "docs" / "CLAIMS.md").read_text(encoding="utf-8") == m.page()


def test_links_between_documents():
    for page in [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md")]:
        for link in re.findall(r"\]\((?!http)([^)#]+)", page.read_text(encoding="utf-8")):
            assert (page.parent / link).exists(), f"{page.name}: {link}"


def test_reproduce_notices_a_changed_number_and_verdict():
    old = {"a": [1.0, 2.0], "passed": True, "closure": 1e-13}
    assert not reproduce.differences({"a": [1.001, 2.0], "passed": True, "closure": -5e-12}, old)
    assert len(reproduce.differences({"a": [1.01, 2.0], "passed": False, "closure": 1e-13}, old)) == 2
