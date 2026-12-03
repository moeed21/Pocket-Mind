from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET, require_POST

from . import analysis
from .models import Idea, Note


def index(request):
    return render(request, "index.html")


def _idea(idea, full=False):
    data = {
        "id": idea.id,
        "title": idea.title,
        "status": idea.status,
        "error": idea.error,
        "notes": idea.notes.count(),
        "updated": idea.updated_at.isoformat(),
    }
    if full:
        data["analysis"] = idea.analysis
        data["voice_notes"] = [
            {
                "id": n.id,
                "transcript": n.transcript,
                "duration": n.duration,
                "created": n.created_at.isoformat(),
                "audio": n.audio.url if n.audio else None,
                "days_left": n.audio_days_left,
            }
            for n in idea.notes.all()
        ]
    return data


@require_GET
def ideas(request):
    return JsonResponse([_idea(i) for i in Idea.objects.all()], safe=False)


@require_GET
def idea_detail(request, pk):
    return JsonResponse(_idea(get_object_or_404(Idea, pk=pk), full=True))


@require_POST
def create_idea(request):
    title = request.POST.get("title", "").strip()[:200] or "Untitled idea"
    return JsonResponse(_idea(Idea.objects.create(title=title)))


@require_POST
def add_note(request, pk=None):
    """Save a voice note (audio + transcript). Without a pk, quick-capture starts a new thread."""
    transcript = request.POST.get("transcript", "").strip()
    if not transcript:
        return JsonResponse({"error": "The transcript is empty. Type what you said, then save again."}, status=400)
    idea = get_object_or_404(Idea, pk=pk) if pk else Idea.objects.create()
    Note.objects.create(
        idea=idea,
        transcript=transcript,
        audio=request.FILES.get("audio", ""),
        duration=int(request.POST.get("duration") or 0),
    )
    idea.save()  # bumps updated_at
    analysis.start(idea.id)
    return JsonResponse({"id": idea.id})


@require_POST
def reanalyze(request, pk):
    analysis.start(get_object_or_404(Idea, pk=pk).id)
    return JsonResponse({"id": pk})
