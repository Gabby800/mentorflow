from django import forms

from .models import AvailabilitySlot, Booking


class AvailabilityForm(forms.ModelForm):
    class Meta:
        model = AvailabilitySlot
        fields = ("start", "end", "title")
        widgets = {
            "start": forms.DateTimeInput(
                attrs={"type": "datetime-local", "class": "form-control rounded-3"}
            ),
            "end": forms.DateTimeInput(
                attrs={"type": "datetime-local", "class": "form-control rounded-3"}
            ),
            "title": forms.TextInput(attrs={"class": "form-control rounded-3", "placeholder": " "}),
        }


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("student_notes",)
        widgets = {
            "student_notes": forms.Textarea(
                attrs={"class": "form-control rounded-3", "rows": 4, "placeholder": " "}
            ),
        }
