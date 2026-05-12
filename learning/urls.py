from django.urls import path

from . import views

app_name = "learning"

urlpatterns = [
    path("quizzes/", views.QuizListView.as_view(), name="quiz_list"),
    path("quizzes/<int:pk>/take/", views.take_quiz, name="quiz_take"),
    path("leaderboard/", views.LeaderboardView.as_view(), name="leaderboard"),
    path("notes/", views.NoteListView.as_view(), name="notes"),
    path("notes/new/", views.NoteCreateView.as_view(), name="note_create"),
    path("planner/", views.PlannerView.as_view(), name="planner"),
    path("planner/new/", views.PlannerCreateView.as_view(), name="planner_create"),
    path("certificates/", views.CertificatePlaceholderView.as_view(), name="certificates"),
]
