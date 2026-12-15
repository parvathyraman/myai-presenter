"""Write a spoken narration script for each slide with the OpenAI API."""

from __future__ import annotations

import json

from .pptx_reader import SlideContent

SYSTEM_PROMPT = """You write spoken narration for a person presenting their own slide deck.
Rules:
- Write in the first person, as the presenter, in natural spoken English.
- Explain the slide; do not read bullet points out word for word.
- Never invent facts, numbers, names or citations that are not on the slide or in the notes.
  If something is unclear, stay general rather than guess.
- If speaker notes exist, treat them as the presenter's own intent and follow them closely.
- Use short sentences that are easy to say aloud. No markdown, emojis, or stage directions.
- Spell out symbols a voice engine may misread (e.g. "%" -> "percent").
- Link naturally from the previous slide where it helps, but do not say "next slide" every time.
Return JSON: {"script": "..."}"""


def _outline(slides: list[SlideContent]) -> str:
    return "\n".join(f"{s.index}. {s.title or '(untitled)'}" for s in slides)


FALLBACK_MODELS = ["gpt-4.1-mini", "gpt-4o-mini", "gpt-5-mini"]
_working_model: dict[str, str] = {}


def _complete(client, model: str, messages: list[dict]) -> str:
    """Call the chat API, falling back to other models or plainer settings if the first try is refused."""
    import openai

    tried = []
    models = [_working_model.get(model, model)] + [m for m in FALLBACK_MODELS if m != model]
    last_error = None
    for m in models:
        for extra in ({"response_format": {"type": "json_object"}, "temperature": 0.6}, {}):
            try:
                resp = client.chat.completions.create(model=m, messages=messages, **extra)
                _working_model[model] = m
                return resp.choices[0].message.content or "{}"
            except openai.AuthenticationError as e:
                raise RuntimeError("OpenAI rejected the API key. Create a new key and update the app's Secrets.") from e
            except openai.RateLimitError as e:
                raise RuntimeError("OpenAI says the account is out of credit or rate-limited. "
                                   "Add credit at platform.openai.com > Billing.") from e
            except (openai.NotFoundError, openai.PermissionDeniedError) as e:  # model missing: try the next one
                last_error = e
                tried.append(m)
                break
            except openai.BadRequestError as e:  # setting not supported: retry plainer, then next model
                last_error = e
                tried.append(m)
                continue
    raise RuntimeError(f"OpenAI couldn't write the script with any of these models: {', '.join(dict.fromkeys(tried))}. "
                       f"Set OPENAI_MODEL in Secrets. Details: {last_error}")


def write_slide_script(
    client,
    model: str,
    slides: list[SlideContent],
    slide: SlideContent,
    *,
    audience: str = "a general audience",
    tone: str = "clear and confident",
    seconds: int = 45,
    extra_instructions: str = "",
) -> str:
    words = int(seconds * 2.4)  # ~145 spoken words per minute
    position = "opening" if slide.index == 1 else ("closing" if slide.index == len(slides) else "middle")
    user = (
        f"Deck outline:\n{_outline(slides)}\n\n"
        f"Audience: {audience}\nTone: {tone}\n"
        f"Target length: about {words} words (~{seconds} seconds).\n"
        f"This is the {position} slide.\n"
        + (f"Extra instructions from the presenter: {extra_instructions}\n" if extra_instructions else "")
        + f"\n{slide.to_prompt_text()}"
    )
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}]
    content = _complete(client, model, messages)
    try:
        return json.loads(content).get("script", "").strip()
    except json.JSONDecodeError:
        return content.strip()


def fallback_script(slide: SlideContent, total: int) -> str:
    """Offline draft built from the slide text, used when no OpenAI key is set.
    It is deliberately plain: it is a starting point for the presenter to edit.
    Speaker notes written as narration (full sentences) are used as they are."""
    notes = " ".join(slide.notes.split())
    if len(notes.split()) >= 12 and notes.rstrip().endswith((".", "!", "?")):
        return notes
    lines = []
    if slide.index == 1:
        lines.append(f"Hello everyone. Today I'm going to talk about {slide.title or 'this topic'}.")
    else:
        lines.append(f"Let's look at {slide.title or 'this slide'}.")
    for b in slide.bullets[:6]:
        b = b.strip().rstrip(".")
        if b:
            lines.append(b[0].upper() + b[1:] + ".")
    for table in slide.tables[:1]:
        if len(table) > 1:
            lines.append(f"This table compares {', '.join(r[0] for r in table[1:4] if r and r[0])}.")
    if slide.index == total:
        lines.append("Thank you for listening.")
    return " ".join(lines)


def write_all_scripts(slides: list[SlideContent], settings, progress=None, **kwargs) -> list[str]:
    scripts = []
    client = None
    if settings.has_openai:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)

    for n, s in enumerate(slides, 1):
        if progress:
            progress(n, len(slides), f"Writing script for slide {s.index}")
        if client is None:
            scripts.append(fallback_script(s, len(slides)))
        else:
            scripts.append(write_slide_script(client, settings.openai_model, slides, s, **kwargs))
    return scripts
