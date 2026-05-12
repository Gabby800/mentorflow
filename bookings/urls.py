from django.urls import path

from . import views

app_name = "bookings"

urlpatterns = [
    path("calendar/", views.CalendarView.as_view(), name="calendar"),
    path("slot/<int:slot_id>/book/", views.BookSlotView.as_view(), name="book"),
    path("manage/", views.ManageBookingsView.as_view(), name="manage"),
    path("<int:pk>/approve/", views.approve_booking, name="approve"),
    path("<int:pk>/reject/", views.reject_booking, name="reject"),
    path("availability/new/", views.AvailabilityCreateView.as_view(), name="availability_create"),
    path("<int:pk>/cancel/", views.cancel_booking, name="cancel"),
    path("<int:pk>/meeting/", views.MeetingRoomView.as_view(), name="meeting"),
    path("reschedule/", views.ReschedulePlaceholderView.as_view(), name="reschedule_help"),
]
