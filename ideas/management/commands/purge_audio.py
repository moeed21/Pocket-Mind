from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from ideas.models import Note


class Command(BaseCommand):
    help = "Delete audio older than AUDIO_RETENTION_DAYS. Transcripts are kept."

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(days=settings.AUDIO_RETENTION_DAYS)
        count = 0
        for note in Note.objects.filter(created_at__lt=cutoff).exclude(audio=""):
            note.audio.delete(save=True)
            count += 1
        self.stdout.write(f"Purged audio from {count} notes")
