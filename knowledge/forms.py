from django import forms

from .models import KnowledgeCategory, KnowledgeEntry


class KnowledgeEntryForm(forms.ModelForm):
    class Meta:
        model = KnowledgeEntry
        fields = ("subject", "topic", "question", "answer", "category")
        widgets = {
            "subject": forms.TextInput(attrs={"class": "form-control rounded-3", "placeholder": " "}),
            "topic": forms.TextInput(attrs={"class": "form-control rounded-3", "placeholder": " "}),
            "question": forms.Textarea(attrs={"class": "form-control rounded-3", "rows": 3, "placeholder": " "}),
            "answer": forms.Textarea(attrs={"class": "form-control rounded-3", "rows": 6, "placeholder": " "}),
            "category": forms.Select(attrs={"class": "form-select rounded-3"}),
        }
