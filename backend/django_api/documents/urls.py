from rest_framework.routers import DefaultRouter
from django.urls import path

from .views import ChatSessionViewSet, DocumentViewSet, ProjectSearchView

router = DefaultRouter()
router.register("documents", DocumentViewSet, basename="document")
router.register("chat-sessions", ChatSessionViewSet, basename="chat-session")

urlpatterns = [
    path("projects/<uuid:project_id>/search/", ProjectSearchView.as_view(), name="project-search"),
] + router.urls
