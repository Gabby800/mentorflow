from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.mail import send_mail
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.generic import CreateView, ListView, TemplateView

from accounts.models import User
from notifications.utils import notify_staff, notify_user

from .forms import AvailabilityForm, BookingForm
from .models import AvailabilitySlot, Booking


def staff_check(user):
    return user.is_authenticated and (user.is_staff or user.role in (User.Role.ADMIN, User.Role.TEACHER))


class CalendarView(LoginRequiredMixin, TemplateView):
    template_name = "bookings/calendar.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        slots = (
            AvailabilitySlot.objects.filter(end__gte=start, is_cancelled=False)
            .select_related("mentor")
            .prefetch_related("bookings")
        )
        open_ids = []
        for s in slots:
            taken = s.bookings.filter(
                status__in=[Booking.Status.PENDING, Booking.Status.APPROVED]
            ).exists()
            if not taken:
                open_ids.append(s.pk)
        ctx["open_slots"] = (
            AvailabilitySlot.objects.filter(pk__in=open_ids).select_related("mentor").order_by("start")
        )
        ctx["all_upcoming_slots"] = slots.order_by("start")
        ctx["my_bookings"] = []
        if self.request.user.is_authenticated:
            ctx["my_bookings"] = (
                Booking.objects.filter(student=self.request.user).select_related("slot", "slot__mentor")[:25]
            )
        ctx["is_staff_view"] = staff_check(self.request.user)
        return ctx


class BookSlotView(LoginRequiredMixin, CreateView):
    model = Booking
    form_class = BookingForm
    template_name = "bookings/book.html"

    def dispatch(self, request, *args, **kwargs):
        self.slot = get_object_or_404(AvailabilitySlot, pk=kwargs["slot_id"], is_cancelled=False)
        if self.slot.end < timezone.now():
            messages.error(request, "This slot is in the past.")
            return redirect("bookings:calendar")
        exists = self.slot.bookings.filter(
            status__in=[Booking.Status.PENDING, Booking.Status.APPROVED]
        ).exists()
        if exists:
            messages.error(request, "This slot is no longer available.")
            return redirect("bookings:calendar")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.student = self.request.user
        form.instance.slot = self.slot
        form.instance.status = Booking.Status.PENDING
        try:
            with transaction.atomic():
                form.save()
        except Exception:
            messages.error(self.request, "Could not book this slot. It may have just been taken.")
            return redirect("bookings:calendar")
        notify_staff(
            f"New booking request from {self.request.user.display_name}.",
            reverse("bookings:manage"),
        )
        try:
            send_mail(
                "Booking received — MentorGlow",
                f"Hi {self.request.user.display_name},\n\nYour consultation request is pending approval.\n",
                settings.DEFAULT_FROM_EMAIL,
                [self.request.user.email],
                fail_silently=True,
            )
        except Exception:
            pass
        messages.success(self.request, "Booking request submitted.")
        return redirect("bookings:calendar")


class ManageBookingsView(UserPassesTestMixin, ListView):
    model = Booking
    template_name = "bookings/manage.html"
    context_object_name = "bookings"
    paginate_by = 30

    def test_func(self):
        return staff_check(self.request.user)

    def get_queryset(self):
        return Booking.objects.select_related("student", "slot", "slot__mentor").order_by("-created_at")


def approve_booking(request, pk):
    if not staff_check(request.user):
        messages.error(request, "Not allowed.")
        return redirect("bookings:calendar")
    b = get_object_or_404(Booking, pk=pk)
    if b.status != Booking.Status.PENDING:
        messages.warning(request, "Booking is not pending.")
        return redirect("bookings:manage")
    b.status = Booking.Status.APPROVED
    b.save()
    b.refresh_from_db()
    notify_user(
        b.student,
        "Your consultation was approved. Join the meeting from your dashboard when it's time.",
        reverse("bookings:meeting", kwargs={"pk": b.pk}),
    )
    try:
        send_mail(
            "Booking approved — MentorGlow",
            f"Your session was approved. Meeting link: {request.build_absolute_uri(reverse('bookings:meeting', kwargs={'pk': b.pk}))}\n",
            settings.DEFAULT_FROM_EMAIL,
            [b.student.email],
            fail_silently=True,
        )
    except Exception:
        pass
    messages.success(request, "Booking approved.")
    return redirect("bookings:manage")


def reject_booking(request, pk):
    if not staff_check(request.user):
        messages.error(request, "Not allowed.")
        return redirect("bookings:calendar")
    b = get_object_or_404(Booking, pk=pk)
    b.status = Booking.Status.REJECTED
    b.save()
    notify_user(b.student, "Your consultation request was not approved this time.", "/bookings/calendar/")
    messages.success(request, "Booking rejected.")
    return redirect("bookings:manage")


class AvailabilityCreateView(UserPassesTestMixin, CreateView):
    model = AvailabilitySlot
    form_class = AvailabilityForm
    template_name = "bookings/availability_form.html"

    def test_func(self):
        return staff_check(self.request.user)

    def form_valid(self, form):
        form.instance.mentor = self.request.user
        messages.success(self.request, "Availability added.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("bookings:calendar")


def cancel_booking(request, pk):
    b = get_object_or_404(Booking, pk=pk, student=request.user)
    if b.status not in (Booking.Status.PENDING, Booking.Status.APPROVED):
        messages.error(request, "This booking cannot be cancelled.")
        return redirect("bookings:calendar")
    b.status = Booking.Status.CANCELLED
    b.save()
    notify_staff(f"{request.user.display_name} cancelled a booking.", reverse("bookings:manage"))
    messages.success(request, "Booking cancelled.")
    return redirect("bookings:calendar")


class MeetingRoomView(LoginRequiredMixin, TemplateView):
    template_name = "bookings/meeting.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        booking = get_object_or_404(Booking, pk=self.kwargs["pk"])
        user = self.request.user
        if booking.student_id != user.id and not staff_check(user):
            raise Http404()
        if booking.status != Booking.Status.APPROVED:
            messages.error(self.request, "Meeting is only available for approved bookings.")
            ctx["booking"] = booking
            return ctx
        booking.save()
        booking.refresh_from_db()
        ctx["booking"] = booking
        ctx["jitsi_domain"] = settings.JITSI_DOMAIN
        ctx["room_name"] = booking.meeting_room_slug
        return ctx


class ReschedulePlaceholderView(LoginRequiredMixin, TemplateView):
    template_name = "bookings/reschedule.html"

