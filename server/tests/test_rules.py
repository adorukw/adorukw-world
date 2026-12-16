from app.core.config import UPLOAD_DIR
from app.modules.media.storage import local_path
from app.modules.post.service import calculate_reading_time


def test_reading_time():
    assert calculate_reading_time("") == 0
    assert calculate_reading_time("字" * 301) == 2
    assert calculate_reading_time("字" * 300 + "`" + "x" * 301 + "`") == 1
    assert calculate_reading_time("字" * 300 + "![](a.jpg)") == 2


def test_paths():
    assert local_path("/adoru-world/uploads/example.jpg") == UPLOAD_DIR / "example.jpg"
    assert local_path("/uploads/../outside") is None
    assert local_path("https://example.org/a.png") is None
