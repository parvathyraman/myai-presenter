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


def _resp(data, code=200):
    r = MagicMock(status_code=code, text=str(data))
    r.json.return_value = data
    return r


def test_did_provider_flow(tmp_path, samples, monkeypatch):
    s = Settings()
    s.did_api_key = "test-key"
    p = DIDProvider(s, poll_seconds=0)
    calls = []

    def fake(method, url, **kw):
        calls.append((method, url, kw))
        if url.endswith("/images"):
            return _resp({"url": "s3://img"})
        if url.endswith("/talks") and method == "POST":
            return _resp({"id": "tlk_1"})
        return _resp({"status": "done", "result_url": "https://x/v.mp4"} if len(calls) > 3 else {"status": "started"})

    p.session.request = fake
    dl = MagicMock()
    dl.__enter__.return_value.iter_content.return_value = [b"video-bytes"]
    monkeypatch.setattr("myai_presenter.avatar.did.requests.get", lambda *a, **k: dl)

    out = p.generate(samples[1], tmp_path / "clip.mp4", text="Hello there")
    assert out.read_bytes() == b"video-bytes"
    body = [c for c in calls if c[1].endswith("/talks") and c[0] == "POST"][0][2]["json"]
    assert body["source_url"] == "s3://img"
    assert body["script"]["type"] == "text" and body["script"]["provider"]["voice_id"] == s.did_voice_id
    assert p.session.headers["Authorization"] == "Basic test-key"


def test_did_retries_with_encoded_key_and_explains_errors(samples):
    import base64
    s = Settings()
    s.did_api_key = "user@mail.com:secret"
    p = DIDProvider(s, poll_seconds=0)
    seen = []

    def fake(method, url, **kw):
        seen.append(p.session.headers["Authorization"])
        if len(seen) == 1:
            return _resp({"description": "Unauthorized"}, 401)
        return _resp({"kind": "InsufficientCreditsError", "description": "not enough credits"}, 402)

    p.session.request = fake
    with pytest.raises(Exception, match="out of credits"):
        p.upload_image(samples[1])
    assert seen[0] == "Basic user@mail.com:secret"
    assert seen[1] == "Basic " + base64.b64encode(b"user@mail.com:secret").decode()


def test_openai_falls_back_to_another_model():
    try:
        import httpx2 as httpx
    except ImportError:
        import httpx
    import openai
    from myai_presenter import script_writer

    script_writer._working_model.clear()
    req = httpx.Request("POST", "https://api.openai.com/v1/chat/completions")
    used = []

    def create(model, messages, **kw):
        used.append(model)
        if model == "retired-model":
            raise openai.NotFoundError("model not found", response=httpx.Response(404, request=req), body=None)
        msg = MagicMock(); msg.content = '{"script": "Hello from the fallback model."}'
        return MagicMock(choices=[MagicMock(message=msg)])

    client = MagicMock()
    client.chat.completions.create = create
    slides = read_pptx_for_test()
    text = script_writer.write_slide_script(client, "retired-model", slides, slides[0])
    assert text == "Hello from the fallback model." and used[0] == "retired-model" and used[1] != "retired-model"


def read_pptx_for_test():
    import tempfile
    d = Path(tempfile.mkdtemp())
    return read_pptx(make_deck(d / "d.pptx"))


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


def test_app_opens_without_password():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not at.exception
    assert any("Add your deck" in m.value for m in at.markdown)


def test_recording_is_cleaned(tmp_path):
    import subprocess
    from myai_presenter.tts import clean_recording
    raw = tmp_path / "raw.wav"
    # 1 s silence + 2 s tone + 1 s silence, quiet
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=300:duration=2",
                    "-af", "volume=0.6,adelay=1000,apad=pad_dur=1", str(raw)], check=True)
    out = clean_recording(raw, tmp_path / "own.mp3")
    info = probe(out)
    assert out.exists() and info["has_audio"] and 1.5 < info["duration"] < 3.6
    # a near-silent recording is kept whole instead of being trimmed to nothing
    quiet = tmp_path / "quiet.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=300:duration=2",
                    "-af", "volume=0.01", str(quiet)], check=True)
    assert probe(clean_recording(quiet, tmp_path / "q.mp3"))["duration"] > 1.5


def test_out_of_did_credits_still_makes_free_video(samples, settings, monkeypatch):
    from myai_presenter.avatar.did import OutOfCreditsError
    from myai_presenter.avatar.mock import MockProvider

    class Broke:
        def generate(self, *a, **k):
            raise OutOfCreditsError("Your D-ID account is out of credits.")

    monkeypatch.setattr("myai_presenter.pipeline.synthesize_free", _fake_voice)
    monkeypatch.setattr("myai_presenter.pipeline.SAMPLE_PHOTO", Path(__file__))  # treat the photo as a real one
    monkeypatch.setattr("myai_presenter.pipeline.get_provider",
                        lambda name, s: Broke() if name == "d-id" else MockProvider(s))
    proj = draft_scripts(create_project(*samples, settings), settings)
    proj.approved = [True] * len(proj.slides)
    warnings = []
    out = render_video(proj, settings, RenderOptions(provider="d-id", voice_mode="d-id"), warnings=warnings)
    assert out.exists() and any("credits ran out" in w for w in warnings)
    assert _mean_volume(out) > -40


def test_clone_text_split():
    from myai_presenter.voice_clone import split_text
    text = " ".join(["This is a sentence that is fairly long and keeps going for a while."] * 40)
    parts = split_text(text)
    assert len(parts) > 1 and all(len(p) <= 900 for p in parts)
    assert " ".join(parts).split() == text.split()


def test_cloned_voice_is_used_for_every_slide(samples, settings, monkeypatch):
    from myai_presenter.avatar.mock import MockProvider
    calls = []

    def fake_clone(text, dest, voice_id, api_key, **kw):
        calls.append(voice_id)
        return _fake_voice(text, dest, None)

    monkeypatch.setattr("myai_presenter.pipeline.synthesize_clone", fake_clone)
    monkeypatch.setattr("myai_presenter.pipeline.get_provider", lambda name, s: MockProvider(s))
    proj = draft_scripts(create_project(*samples, settings), settings)
    proj.approved = [True] * len(proj.slides)
    out = render_video(proj, settings, RenderOptions(provider="mock", voice_mode="clone", clone_voice_id="svc-test"))
    assert out.exists() and calls == ["svc-test"] * len(proj.slides)
    assert _mean_volume(out) > -40


def test_clone_voice_id_from_sarvam_response():
    from sarvamai.types import VoiceLibraryCreateResponse
    from myai_presenter.voice_clone import _find_voice_id
    res = VoiceLibraryCreateResponse(status="success", data={"voice_id": "svc-123", "status": "ready"})
    assert _find_voice_id(res) == "svc-123"
    assert _find_voice_id({"status": "success", "data": {"voice_id": "svc-9"}}) == "svc-9"
