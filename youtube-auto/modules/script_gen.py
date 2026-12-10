"""Write a short Gospel scene and its matching storyboard."""
import logging
import re
from urllib.parse import quote

import requests

from config import SHORTS_MAX_IMAGES
from modules.ai_text import chat_complete

logger = logging.getLogger(__name__)


def generate_shorts_script(topic_config: dict) -> dict:
    topic = topic_config["topic"]
    requested = topic_config["bible_reference"]
    response = requests.get(f"https://bible-api.com/{quote(requested, safe='')}",
                            params={"translation": "web"}, timeout=20)
    response.raise_for_status()
    passage = response.json()
    bible_ref = passage["reference"]
    source = passage["text"].strip()
    if not source:
        raise ValueError(f"Missing Scripture text for {requested}")
    prompt = f"""Write a vertical short about one moment in {bible_ref}.
Editorial brief: {topic}. Listener: {topic_config.get("viewer_struggle", "")}.
Source text (World English Bible): {source}
Check every narrated action and its sequence against this text before returning the script.
Choose one detail the passage actually gives. Open inside that action. For a teaching,
use its own image or words. Preserve the order of events, distinguish reflection from
Scripture, paraphrase faithfully, and never invent dialogue, motives or promises.
End with one quiet, specific invitation the listener can act on.

Use 4 to {SHORTS_MAX_IMAGES} shots and 55-85 spoken English words in total. Each shot
has one complete spoken beat. Vary sentence length; use punctuation for breathing.
Write a compact, standalone visual direction for each image. Keep the final shot
inside the same scene as the turning point. Repeat identifying
clothing, object, light direction and setting for continuity. Change the framing
only when the story needs it. Use faceless figures, textured oil paint and warm
umber light. Describe the exact visible action in the spoken line.
Return only blocks of the following form, with no preamble or markdown:
[SCENE: a concise visual direction]
One line of narration."""
    system = ("Write for Spiritus, a contemplative, Catholic-friendly Bible channel. "
              "Use natural spoken English, concrete details and a reverent voice. "
              "Avoid sensational hooks, coercive appeals and generic engagement prompts.")
    for attempt in range(2):
        raw = chat_complete(prompt, system=system, temperature=0.7)
        scenes = _parse_scenes(raw)
        narration = "\n".join(scene["text"] for scene in scenes)
        words = len(narration.split())
        if (4 <= len(scenes) <= SHORTS_MAX_IMAGES and 30 <= words <= 90
                and all(scene["text"] and scene["visual_prompt"] for scene in scenes)):
            return {"topic": topic, "script": raw, "clean_script": narration,
                    "scenes": scenes, "word_count": words, "bible_reference": bible_ref}
        prompt += (f"\nRewrite the whole storyboard. The last response yielded "
                   f"{len(scenes)} scenes and {words} words. Every shot needs a spoken line.")
    raise ValueError(f"Invalid Shorts storyboard: {len(scenes)} scenes, {words} words")


def _parse_scenes(script_text: str) -> list[dict]:
    pattern = r"\[SCENE(?:-[\w]+)?:\s*([^\]]*)\](.*?)(?=\[SCENE|\Z)"
    return [
        {"visual_prompt": visual.strip(), "text": " ".join(spoken.split()).strip('"')}
        for visual, spoken in re.findall(pattern, script_text, re.DOTALL)
    ]


def save_script(script_text: str, filename: str, output_dir) -> str:
    filepath = output_dir / f"{filename}.txt"
    filepath.write_text(script_text, encoding="utf-8")
    logger.info("Saved script: %s", filepath)
    return str(filepath)
