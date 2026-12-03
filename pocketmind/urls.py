from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from ideas import views

urlpatterns = [
    path("", views.index),
    path("api/ideas", views.ideas),
    path("api/ideas/new", views.create_idea),
    path("api/ideas/<int:pk>", views.idea_detail),
    path("api/ideas/<int:pk>/notes", views.add_note),
    path("api/ideas/<int:pk>/analyze", views.reanalyze),
    path("api/notes", views.add_note),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
