from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import DetailView, FormView, ListView

from notifications.utils import notify_staff

from .forms import SupportMessageForm, SupportThreadForm
from .models import SupportMessage, SupportThread
from accounts.models import User


def staff_check(user):
    return user.is_authenticated and (user.is_staff or user.role in (User.Role.ADMIN, User.Role.TEACHER))


class SupportThreadListView(LoginRequiredMixin, ListView):
    template_name = "support/list.html"
    context_object_name = "threads"

    def get_queryset(self):
        if staff_check(self.request.user):
            return SupportThread.objects.select_related("user").order_by("-created_at")
        return SupportThread.objects.filter(user=self.request.user).order_by("-created_at")


class SupportThreadCreateView(LoginRequiredMixin, FormView):
    form_class = SupportThreadForm
    template_name = "support/thread_form.html"

    def form_valid(self, form):
        thread = SupportThread.objects.create(
            user=self.request.user,
            subject=form.cleaned_data["subject"],
        )
        SupportMessage.objects.create(
            thread=thread,
            sender=self.request.user,
            body=form.cleaned_data["first_message"],
        )
        notify_staff(
            f"New support thread: {thread.subject}",
            reverse("support:thread", kwargs={"pk": thread.pk}),
        )
        messages.success(self.request, "Message sent. Our team will respond here.")
        return redirect("support:thread", pk=thread.pk)


class SupportThreadDetailView(LoginRequiredMixin, DetailView):
    model = SupportThread
    template_name = "support/thread.html"
    context_object_name = "thread"

    def get_queryset(self):
        qs = SupportThread.objects.select_related("user").prefetch_related("messages__sender")
        if staff_check(self.request.user):
            return qs
        return qs.filter(user=self.request.user)


@login_required
def reply_support(request, pk):
    thread = get_object_or_404(SupportThread, pk=pk)
    if not staff_check(request.user) and thread.user_id != request.user.id:
        messages.error(request, "Not allowed.")
        return redirect("support:list")
    if request.method != "POST":
        return redirect("support:thread", pk=pk)
    form = SupportMessageForm(request.POST)
    if form.is_valid():
        SupportMessage.objects.create(thread=thread, sender=request.user, body=form.cleaned_data["body"])
        if staff_check(request.user):
            from notifications.utils import notify_user

            notify_user(
                thread.user,
                f"Support replied: {thread.subject}",
                reverse("support:thread", kwargs={"pk": thread.pk}),
            )
        else:
            notify_staff(
                f"User replied on support: {thread.subject}",
                reverse("support:thread", kwargs={"pk": thread.pk}),
            )
        messages.success(request, "Sent.")
    return redirect("support:thread", pk=pk)
