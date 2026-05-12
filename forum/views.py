from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from accounts.models import User
from notifications.utils import notify_staff

from .forms import ForumCommentForm, ForumReportForm, ForumThreadForm
from .models import ForumComment, ForumLike, ForumReport, ForumThread


def staff_check(user):
    return user.is_authenticated and (user.is_staff or user.role in (User.Role.ADMIN, User.Role.TEACHER))


class ForumThreadListView(ListView):
    model = ForumThread
    template_name = "forum/list.html"
    context_object_name = "threads"
    paginate_by = 20


class ForumThreadDetailView(DetailView):
    model = ForumThread
    template_name = "forum/thread.html"
    context_object_name = "thread"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["comment_form"] = ForumCommentForm()
        return ctx


class ForumThreadCreateView(LoginRequiredMixin, CreateView):
    model = ForumThread
    form_class = ForumThreadForm
    template_name = "forum/thread_form.html"
    success_url = reverse_lazy("forum:list")

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "Discussion started.")
        return super().form_valid(form)


@login_required
def add_comment(request, pk):
    thread = get_object_or_404(ForumThread, pk=pk)
    if thread.is_locked:
        messages.error(request, "This thread is locked.")
        return redirect("forum:thread", pk=pk)
    if request.method != "POST":
        return redirect("forum:thread", pk=pk)
    form = ForumCommentForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Could not post comment.")
        return redirect("forum:thread", pk=pk)
    parent_id = request.POST.get("parent_id")
    parent = None
    if parent_id:
        parent = get_object_or_404(ForumComment, pk=parent_id, thread=thread)
    c = ForumComment.objects.create(
        thread=thread,
        author=request.user,
        parent=parent,
        body=form.cleaned_data["body"],
    )
    if len(form.cleaned_data["body"]) < 5:
        messages.warning(request, "Very short posts may be flagged as spam.")
    messages.success(request, "Posted.")
    return redirect("forum:thread", pk=pk)


@login_required
def like_comment(request, pk):
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    c = get_object_or_404(ForumComment, pk=pk)
    ForumLike.objects.get_or_create(comment=c, user=request.user)
    return redirect("forum:thread", pk=c.thread_id)


@login_required
def report_comment(request, pk):
    comment = get_object_or_404(ForumComment, pk=pk)
    if request.method == "POST":
        form = ForumReportForm(request.POST)
        if form.is_valid() and request.user.is_authenticated:
            ForumReport.objects.create(
                comment=comment,
                reporter=request.user,
                reason=form.cleaned_data["reason"],
            )
            notify_staff("A forum comment was reported.", f"/forum/{comment.thread_id}/")
            messages.success(request, "Report submitted. Moderators will review it.")
            return redirect("forum:thread", pk=comment.thread_id)
    return redirect("forum:thread", pk=comment.thread_id)


class ModerationQueueView(UserPassesTestMixin, ListView):
    model = ForumReport
    template_name = "forum/moderation.html"
    context_object_name = "reports"
    paginate_by = 50

    def test_func(self):
        return staff_check(self.request.user)

    def get_queryset(self):
        return ForumReport.objects.filter(status=ForumReport.Status.OPEN).select_related(
            "comment", "comment__thread", "reporter"
        )


def moderate_hide(request, pk):
    if not staff_check(request.user):
        messages.error(request, "Not allowed.")
        return redirect("forum:list")
    c = get_object_or_404(ForumComment, pk=pk)
    c.is_removed = True
    c.save(update_fields=["is_removed"])
    ForumReport.objects.filter(comment=c).update(status=ForumReport.Status.ACTIONED)
    messages.success(request, "Comment hidden.")
    return redirect("forum:moderation")


def moderate_dismiss_report(request, pk):
    if not staff_check(request.user):
        return redirect("forum:list")
    r = get_object_or_404(ForumReport, pk=pk)
    r.status = ForumReport.Status.DISMISSED
    r.save(update_fields=["status"])
    return redirect("forum:moderation")
