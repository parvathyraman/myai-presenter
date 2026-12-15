"""Run with:  pytest -q
These tests need FFmpeg but no API keys (D-ID calls are simulated)."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from myai_presenter.avatar.did import DIDProvider
from myai_presenter.composer import probe
from myai_presenter.config import Settings
from myai_presenter.pipeline import RenderOptions, create_project, draft_scripts, render_video
from myai_presenter.pptx_reader import read_pptx
from tests.make_samples import make_deck, make_photo


@pytest.fixture()
def samples(tmp_path):
    return make_deck(tmp_path / "deck.pptx"), make_photo(tmp_path / "photo.jpg")


@pytest.fixture()
def settings(tmp_path):
    s = Settings()
    s.openai_api_key = ""          # force the offline script fallback
    s.work_dir = str(tmp_path / "ws")
    return s


def test_reader_extracts_titles_bullets_tables_notes(samples):
    slides = read_pptx(samples[0])
    assert [s.title for s in slides] == ["Predicting Student Dropout with Data", "Method", "Results", "Thank you"]
    assert "Engineered attendance and grade-trend features" in slides[1].bullets
    assert slides[2].tables[0][2] == ["Gradient boosting", "0.86", "0.75"]
    assert "motivation" in slides[0].notes


def test_render_requires_approval(samples, settings):
    proj = draft_scripts(create_project(*samples, settings), settings)
    with pytest.raises(ValueError, match="Approve"):
        render_video(proj, settings, RenderOptions(provider="mock"))


def test_full_pipeline_with_mock_avatar(samples, settings):
    proj = draft_scripts(create_project(*samples, settings), settings)
    proj.approved = [True] * len(proj.slides)
    out = render_video(proj, settings, RenderOptions(provider="mock"))
    info = probe(out)
    assert info["has_audio"] and info["duration"] > 5


def test_did_provider_flow(tmp_path, samples, monkeypatch):
    s = Settings()
    s.did_api_key = "test-key"
    p = DIDProvider(s, poll_seconds=0)

    def resp(data, code=200):
        r = MagicMock(status_code=code)
        r.json.return_value = data
        return r

    p.session.post = MagicMock(side_effect=[resp({"url": "s3://img"}), resp({"id": "tlk_1"})])
    p.session.get = MagicMock(side_effect=[resp({"status": "started"}),
                                           resp({"status": "done", "result_url": "https://x/v.mp4"})])
    dl = MagicMock()
    dl.__enter__.return_value.iter_content.return_value = [b"video-bytes"]
    monkeypatch.setattr("myai_presenter.avatar.did.requests.get", lambda *a, **k: dl)

    out = p.generate(samples[1], tmp_path / "clip.mp4", text="Hello there")
    assert out.read_bytes() == b"video-bytes"
    body = p.session.post.call_args_list[1].kwargs["json"]
    assert body["source_url"] == "s3://img"
    assert body["script"]["type"] == "text" and body["script"]["provider"]["voice_id"] == s.did_voice_id
    assert p.session.headers["Authorization"] == "Basic test-key"


def _fake_voice(text, out_path, voice="x", rate="+0%"):
    import subprocess
    dur = max(1.0, len(text.split()) / 2.5)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"sine=frequency=300:duration={dur:.2f}", str(out_path)], check=True)
    return out_path


def _mean_volume(path):
    import re
    import subprocess
    err = subprocess.run(["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.search(r"mean_volume: (-?[\d.]+)", err).group(1))


def test_demo_mode_uses_free_voice(samples, settings, monkeypatch):
    monkeypatch.setattr("myai_presenter.pipeline.synthesize_free", _fake_voice)
    proj = draft_scripts(create_project(*samples, settings), settings)
    proj.approved = [True] * len(proj.slides)
    warnings = []
    out = render_video(proj, settings, RenderOptions(provider="mock", voice_mode="d-id"), warnings=warnings)
    assert warnings == []
    assert _mean_volume(out) > -40          # narration is audible


def test_free_voice_failure_falls_back_to_silent_preview(samples, settings, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("network down")
    monkeypatch.setattr("myai_presenter.pipeline.synthesize_free", boom)
    proj = draft_scripts(create_project(*samples, settings), settings)
    proj.approved = [True] * len(proj.slides)
    warnings = []
    out = render_video(proj, settings, RenderOptions(provider="mock", voice_mode="free"), warnings=warnings)
    assert out.exists() and len(warnings) == 1 and "couldn't be reached" in warnings[0]


def test_password_gate(monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("APP_PASSWORD", "letmein")
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    def unlocked():
        return any("Upload your deck" in m.value for m in at.markdown)
    assert not unlocked()                                        # app hidden
    at.text_input[0].input("wrong").run()
    assert at.error and "password isn't right" in at.error[0].value
    at.text_input[0].input("letmein").run()
    assert unlocked()                                            # app unlocked
