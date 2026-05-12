from django import forms

from accounts.forms import validate_upload_extension

from .models import AssignmentRequest, AssignmentResponse

ALLOWED_ASSIGN = {"pdf", "doc", "docx", "png", "jpg", "jpeg", "gif", "webp"}


class AssignmentRequestForm(forms.ModelForm):
    class Meta:
        model = AssignmentRequest
        fields = ("title", "question", "file")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control rounded-3", "placeholder": " "}),
            "question": forms.Textarea(attrs={"class": "form-control rounded-3", "rows": 5, "placeholder": " "}),
            "file": forms.FileInput(attrs={"class": "form-control rounded-3"}),
        }

    def clean_file(self):
        f = self.cleaned_data.get("file")
        if f:
            validate_upload_extension(f.name, ALLOWED_ASSIGN)
        return f


class AssignmentResponseForm(forms.ModelForm):
    class Meta:
        model = AssignmentResponse
        fields = ("body",)
        widgets = {
            "body": forms.Textarea(attrs={"class": "form-control rounded-3", "rows": 6, "placeholder": " "}),
        }
