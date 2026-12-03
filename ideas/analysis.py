"""Assumption mapping: find hidden assumptions, rank by fragility, suggest a test for each."""
import json
import re
import threading

import anthropic
from django.conf import settings
from django.db import connection

from .models import Idea

SYSTEM = """You are an assumption cartographer. The user shares voice-note transcripts about one plan or idea. They are spoken, so expect rambling.
1. Find the hidden assumptions the plan silently depends on (5 to 8, specific to this idea, never generic startup advice).
2. Rate each one's fragility: "high" (the plan collapses if it is wrong), "medium" (it hurts but is recoverable), "low" (barely matters).
3. For each, say briefly why it may be wrong and give one cheap, concrete way to test it this week.
Order high first, then medium, then low.
Reply with JSON only, no markdown:
{"title": "<at most 8 words>", "assumptions": [{"assumption": "...", "fragility": "high|medium|low", "why_shaky": "...", "how_to_test": "..."}]}"""


def run(idea_id):
    try:
        idea = Idea.objects.get(pk=idea_id)
        try:
            notes = "\n\n".join(f"Note {n}: {note.transcript}" for n, note in enumerate(idea.notes.all(), 1))
            reply = anthropic.Anthropic().messages.create(
                model=settings.CLAUDE_MODEL,
                max_tokens=3000,
                system=SYSTEM,
                messages=[{"role": "user", "content": notes}],
            )
            data = json.loads(re.search(r"\{.*\}", reply.content[0].text, re.S).group(0))
            idea.analysis = data["assumptions"]
            if idea.title == "Untitled idea" and data.get("title"):
                idea.title = data["title"][:200]
            idea.status, idea.error = "ready", ""
        except Exception as exc:
            idea.status, idea.error = "error", str(exc)[:300]
        idea.save()
    finally:
        connection.close()


def start(idea_id):
    """Mark the idea as processing and analyse it in a background thread."""
    Idea.objects.filter(pk=idea_id).update(status="processing")
    threading.Thread(target=run, args=(idea_id,), daemon=True).start()
