from django import forms

from .models import SupportMessage


class SupportThreadForm(forms.Form):
    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={"class": "form-control rounded-3", "placeholder": " "}),
    )
    first_message = forms.CharField(
        label="Message",
        widget=forms.Textarea(attrs={"class": "form-control rounded-3", "rows": 5, "placeholder": " "}),
    )


class SupportMessageForm(forms.ModelForm):
    class Meta:
        model = SupportMessage
        fields = ("body",)
        widgets = {
            "body": forms.Textarea(attrs={"class": "form-control rounded-3", "rows": 4, "placeholder": " "}),
        }
