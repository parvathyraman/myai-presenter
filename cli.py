"""Command-line runner (no web UI).

Examples:
  # Free offline test (no lip sync, no API keys needed)
  python cli.py deck.pptx photo.jpg --provider mock --yes

  # Real run: draft scripts, stop so you can edit them, then render
  python cli.py deck.pptx photo.jpg --draft-only
  #   edit workspace/<id>/project.json  ->  "scripts": [...]
  python cli.py --project workspace/<id> --render --yes
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from myai_presenter.config import get_settings
from myai_presenter.pipeline import Project, RenderOptions, create_project, draft_scripts, render_video


def progress(i, n, msg):
    print(f"[{i}/{n}] {msg}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="MyAI Presenter")
    ap.add_argument("pptx", nargs="?")
    ap.add_argument("photo", nargs="?")
    ap.add_argument("--project", help="existing project folder to resume")
    ap.add_argument("--draft-only", action="store_true", help="stop after writing scripts")
    ap.add_argument("--render", action="store_true", help="render an existing project")
    ap.add_argument("--yes", action="store_true", help="approve all scripts without review")
    ap.add_argument("--provider", default="d-id", choices=["d-id", "mock"])
    ap.add_argument("--voice-mode", default="d-id", choices=["d-id", "free", "openai"])
    ap.add_argument("--voice-id")
    ap.add_argument("--layout", default="sidebar", choices=["sidebar", "overlay"])
    ap.add_argument("--position", default="bottom-right")
    ap.add_argument("--shape", default="circle", choices=["circle", "rounded"])
    ap.add_argument("--audience", default="a general audience")
    ap.add_argument("--tone", default="clear and confident")
    ap.add_argument("--seconds", type=int, default=45)
    a = ap.parse_args()
    s = get_settings()

    if a.project:
        proj = Project.load(Path(a.project))
    else:
        if not (a.pptx and a.photo):
            ap.error("pptx and photo are required unless --project is given")
        proj = create_project(Path(a.pptx), Path(a.photo), s)
        print(f"Project: {proj.root}  ({len(proj.slides)} slides, rendered via {proj.render_method})")
        draft_scripts(proj, s, progress=progress, audience=a.audience, tone=a.tone, seconds=a.seconds)
        for sl, sc in zip(proj.slides, proj.scripts):
            print(f"\n--- Slide {sl.index}: {sl.title}\n{sc}")
        if a.draft_only:
            print(f"\nEdit the scripts in {proj.json_path}, then run:\n  python cli.py --project {proj.root} --render --yes")
            return 0

    if a.yes:
        proj.approved = [True] * len(proj.slides)
        proj.save()
    elif not all(proj.approved):
        print("Scripts are not approved. Review them, then re-run with --yes.")
        return 1

    out = render_video(proj, s, RenderOptions(provider=a.provider, voice_mode=a.voice_mode, voice_id=a.voice_id,
                                              layout=a.layout, position=a.position, shape=a.shape), progress=progress)
    print(f"\nDone: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
