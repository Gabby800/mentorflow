from django import forms

from .models import ForumComment, ForumReport, ForumThread


class ForumThreadForm(forms.ModelForm):
    class Meta:
        model = ForumThread
        fields = ("title", "body")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control rounded-3", "placeholder": " "}),
            "body": forms.Textarea(attrs={"class": "form-control rounded-3", "rows": 5, "placeholder": " "}),
        }


class ForumCommentForm(forms.ModelForm):
    class Meta:
        model = ForumComment
        fields = ("body",)
        widgets = {
            "body": forms.Textarea(attrs={"class": "form-control rounded-3", "rows": 4, "placeholder": " "}),
        }


class ForumReportForm(forms.ModelForm):
    class Meta:
        model = ForumReport
        fields = ("reason",)
        widgets = {
            "reason": forms.TextInput(attrs={"class": "form-control rounded-3", "placeholder": " "}),
        }
