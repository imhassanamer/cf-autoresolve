from pathlib import Path

from cf_autoresolve.core import _find_checkbox_by_contours, classify


def test_classify_states() -> None:
    assert classify("Verify you are human", "") == "challenge"
    assert classify("Attention Required! | Cloudflare", "") == "blocked"
    assert classify("Example Domain", "Welcome") == "ready"


def test_find_checkbox_by_contours_fixture() -> None:
    fixture = Path(__file__).resolve().parent / "fixtures" / "challenge_page.png"
    assert fixture.exists()
    data = fixture.read_bytes()
    result = _find_checkbox_by_contours(data)
    # Without OpenCV installed, helper returns None cleanly; with OpenCV it returns a tuple.
    assert result is None or (isinstance(result, tuple) and len(result) == 2)
