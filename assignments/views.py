from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from accounts.models import User
from notifications.utils import notify_staff, notify_user

from .forms import AssignmentRequestForm, AssignmentResponseForm
from .models import AssignmentRequest, AssignmentResponse


def staff_check(user):
    return user.is_authenticated and (user.is_staff or user.role in (User.Role.ADMIN, User.Role.TEACHER))


class AssignmentListView(LoginRequiredMixin, ListView):
    model = AssignmentRequest
    template_name = "assignments/list.html"
    context_object_name = "requests"
    paginate_by = 20

    def get_queryset(self):
        qs = AssignmentRequest.objects.select_related("student")
        if staff_check(self.request.user):
            return qs
        return qs.filter(student=self.request.user)


class AssignmentCreateView(LoginRequiredMixin, CreateView):
    model = AssignmentRequest
    form_class = AssignmentRequestForm
    template_name = "assignments/form.html"
    success_url = reverse_lazy("assignments:list")

    def form_valid(self, form):
        form.instance.student = self.request.user
        messages.success(self.request, "Assignment help request submitted.")
        notify_staff("New assignment help request.", reverse("assignments:list"))
        return super().form_valid(form)


class AssignmentDetailView(LoginRequiredMixin, DetailView):
    model = AssignmentRequest
    template_name = "assignments/detail.html"
    context_object_name = "req"

    def get_queryset(self):
        qs = AssignmentRequest.objects.select_related("student").prefetch_related("responses__author")
        if staff_check(self.request.user):
            return qs
        return qs.filter(student=self.request.user)


class AssignmentReplyView(UserPassesTestMixin, CreateView):
    model = AssignmentResponse
    form_class = AssignmentResponseForm
    template_name = "assignments/reply.html"

    def test_func(self):
        return staff_check(self.request.user)

    def dispatch(self, request, *args, **kwargs):
        self.parent_request = get_object_or_404(AssignmentRequest, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.request = self.parent_request
        form.instance.author = self.request.user
        messages.success(self.request, "Response posted.")
        notify_user(
            self.parent_request.student,
            f"A mentor replied to: {self.parent_request.title}",
            reverse("assignments:detail", kwargs={"pk": self.parent_request.pk}),
        )
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("assignments:detail", kwargs={"pk": self.parent_request.pk})
