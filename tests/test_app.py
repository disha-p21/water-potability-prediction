"""Every page renders without exceptions; key interactions work."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PAGES = ["home", "screen", "batch", "explorer", "performance", "benchmark", "standards", "about"]


@pytest.fixture(scope="module")
def streamlit_app():
    return AppTest.from_file(APP, default_timeout=120).run()


@pytest.mark.parametrize("page", PAGES)
def test_page_renders(streamlit_app, page):
    streamlit_app.switch_page(f"views/{page}.py").run()
    assert not streamlit_app.exception, [e.message for e in streamlit_app.exception]
    assert streamlit_app.title, f"{page} has no title"


def test_screen_sample_flow(streamlit_app):
    streamlit_app.switch_page("views/screen.py").run()
    next(b for b in streamlit_app.button if b.label == "Screen this sample").click().run()
    assert not streamlit_app.exception
    assert any("verdict" in m.value for m in streamlit_app.markdown)


def test_batch_demo_flow(streamlit_app):
    streamlit_app.switch_page("views/batch.py").run()
    next(b for b in streamlit_app.button if b.label.startswith("Try 300")).click().run()
    assert not streamlit_app.exception
    assert any("Screened 300 rows" in s.value for s in streamlit_app.success)
