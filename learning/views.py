from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, TemplateView

from .models import Quiz, QuizAttempt, QuizQuestion, StudyNote, StudyPlanItem


class QuizListView(ListView):
    model = Quiz
    template_name = "learning/quiz_list.html"
    context_object_name = "quizzes"


def take_quiz(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    questions = list(quiz.questions.all())
    if request.method == "POST":
        score = 0
        for q in questions:
            ans = request.POST.get(f"q_{q.pk}", "").lower()
            if ans == q.correct.lower():
                score += 1
        if request.user.is_authenticated:
            QuizAttempt.objects.create(user=request.user, quiz=quiz, score=score, total=len(questions))
        messages.success(request, f"Score: {score}/{len(questions)}")
        return redirect("learning:quiz_list")
    return render(request, "learning/quiz_take.html", {"quiz": quiz, "questions": questions})


class LeaderboardView(TemplateView):
    template_name = "learning/leaderboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from django.contrib.auth import get_user_model

        User = get_user_model()
        rows = (
            User.objects.filter(quiz_attempts__isnull=False)
            .annotate(attempts=Count("quiz_attempts"), total_score=Sum("quiz_attempts__score"))
            .order_by("-total_score")[:20]
        )
        ctx["rows"] = rows
        return ctx


class NoteListView(LoginRequiredMixin, ListView):
    model = StudyNote
    template_name = "learning/notes_list.html"
    context_object_name = "notes"

    def get_queryset(self):
        return StudyNote.objects.filter(user=self.request.user)


class NoteCreateView(LoginRequiredMixin, CreateView):
    model = StudyNote
    fields = ("title", "body")
    template_name = "learning/note_form.html"
    success_url = reverse_lazy("learning:notes")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["title"].widget.attrs.update({"class": "form-control rounded-3", "placeholder": " "})
        form.fields["body"].widget.attrs.update(
            {"class": "form-control rounded-3", "rows": 8, "placeholder": " "}
        )
        return form

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class PlannerView(LoginRequiredMixin, ListView):
    model = StudyPlanItem
    template_name = "learning/planner.html"
    context_object_name = "items"

    def get_queryset(self):
        return StudyPlanItem.objects.filter(user=self.request.user)


class PlannerCreateView(LoginRequiredMixin, CreateView):
    model = StudyPlanItem
    fields = ("title", "due", "done")
    template_name = "learning/planner_form.html"
    success_url = reverse_lazy("learning:planner")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["title"].widget.attrs.update({"class": "form-control rounded-3", "placeholder": " "})
        form.fields["due"].widget.attrs.update({"class": "form-control rounded-3"})
        form.fields["done"].widget.attrs.update({"class": "form-check-input"})
        return form

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class CertificatePlaceholderView(LoginRequiredMixin, TemplateView):
    template_name = "learning/certificates.html"
