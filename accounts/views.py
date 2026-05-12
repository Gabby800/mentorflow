from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView, PasswordResetView
from django.contrib.auth.views import (
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
)
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import FormView, UpdateView
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator

from notifications.utils import notify_user

from .forms import EmailLoginForm, ProfileForm, StudentRegistrationForm
from .models import EmailVerificationToken, User


class StudentRegisterView(FormView):
    template_name = "accounts/register.html"
    form_class = StudentRegistrationForm

    @method_decorator(ratelimit(key="ip", rate="5/h", method="POST", block=True))
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        token = EmailVerificationToken.create_for_user(user)
        link = self.request.build_absolute_uri(
            reverse("accounts:verify_email", kwargs={"token": token.token})
        )
        try:
            send_mail(
                subject="Verify your MentorGlow account",
                message=f"Hi {user.display_name},\n\nVerify your email: {link}\n",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception:
            messages.warning(
                self.request,
                "Account created. Email could not be sent; ask an admin to verify your email or check console.",
            )
        else:
            messages.success(self.request, "Check your email for a verification link.")
        login(self.request, user)
        notify_user(user, "Welcome to MentorGlow. Complete your profile anytime.", "/dashboard/student/")
        return redirect("dashboard:student_home")


class EmailLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = EmailLoginForm
    redirect_authenticated_user = True

    @method_decorator(ratelimit(key="ip", rate="30/h", method="POST", block=True))
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = "accounts/profile.html"

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        messages.success(self.request, "Profile updated.")
        return reverse("accounts:profile")


def verify_email(request, token):
    vt = get_object_or_404(EmailVerificationToken, token=token)
    if not vt.is_valid():
        messages.error(request, "This verification link has expired.")
        return redirect("accounts:login")
    user = vt.user
    user.is_email_verified = True
    user.save(update_fields=["is_email_verified"])
    vt.consume()
    messages.success(request, "Your email is verified.")
    return redirect("dashboard:home")


def role_redirect(request):
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    if request.user.role == User.Role.ADMIN or request.user.is_staff:
        return redirect("dashboard:admin_home")
    if request.user.role == User.Role.TEACHER:
        return redirect("dashboard:teacher_home")
    return redirect("dashboard:student_home")
