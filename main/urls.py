from django.urls import path
from .views import notes_view, tags_view

urlpatterns = [
    path('notes/', notes_view),
    path('tags/', tags_view),
]