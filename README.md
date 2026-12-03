# Pocket Mind

Talk an idea out loud. Pocket Mind keeps the audio and transcript, then asks Claude to map the hidden assumptions behind the idea, rank them by fragility, and suggest a cheap test for each one.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your-key-here
python manage.py makemigrations ideas
python manage.py migrate
python manage.py runserver
```

Open http://localhost:8000 in Chrome or Safari. The microphone only works on localhost or HTTPS, so to try it on your phone use a tunnel such as ngrok.

## How it works

- **Browser:** `MediaRecorder` captures the audio and the Web Speech API transcribes it live. The transcript box is editable, and typing works in browsers without speech recognition.
- **Django:** stores threads, notes and audio in SQLite. Saving a note starts a background thread that sends every transcript in the thread to Claude and stores the structured result.
- **Notifications:** the page polls every 4 seconds and shows a browser notification when an analysis finishes.
- **Retention:** `python manage.py purge_audio` deletes audio older than 30 days and keeps transcripts. Run it daily with cron.
- **Model:** set `CLAUDE_MODEL` to change it (default `claude-sonnet-5-5`).

## Not built yet

User accounts, a Celery and Redis task queue, server-side Whisper transcription, push notifications while the tab is closed, and a native mobile app.
