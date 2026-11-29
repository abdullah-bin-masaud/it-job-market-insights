import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analyze import region, seniority  # noqa: E402
from skills import find_skills  # noqa: E402


def test_seniority_from_title():
    assert seniority("Junior Python Developer") == "Entry / Junior"
    assert seniority("Graduate Software Engineer") == "Entry / Junior"
    assert seniority("Senior Backend Engineer") == "Senior / Lead"
    assert seniority("Software Engineer") == "Mid / Unspecified"


def test_region_from_location():
    assert region("Lahore, Pakistan") == "Pakistan"
    assert region("Home based - Worldwide") == "Remote - worldwide"
    assert region("USA Only") == "North America"
    assert region("Berlin, Germany") == "Europe / EMEA"


def test_skill_detection_avoids_false_go():
    assert "Go" not in find_skills("You will go the extra mile")
    assert {"Python", "Go"} <= set(find_skills("Python, Go, Rust"))
