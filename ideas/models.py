from django.conf import settings
from django.db import models
from django.utils import timezone


class Idea(models.Model):
    """One thread per idea. Every voice note on the idea feeds the same analysis."""

    title = models.CharField(max_length=200, default="Untitled idea")
    status = models.CharField(max_length=12, default="idle")  # idle | processing | ready | error
    analysis = models.JSONField(default=list, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]


class Note(models.Model):
    idea = models.ForeignKey(Idea, related_name="notes", on_delete=models.CASCADE)
    transcript = models.TextField()  # kept permanently
    audio = models.FileField(upload_to="audio/", blank=True)  # purged after AUDIO_RETENTION_DAYS
    duration = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    @property
    def audio_days_left(self):
        if not self.audio:
            return None
        return max(settings.AUDIO_RETENTION_DAYS - (timezone.now() - self.created_at).days, 0)
