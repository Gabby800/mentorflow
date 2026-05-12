from django import forms

from accounts.forms import validate_upload_extension

from .models import Resource, ResourceCategory

ALLOWED_LIB = {"pdf", "doc", "docx", "ppt", "pptx", "mp4", "zip", "png", "jpg", "jpeg"}


class ResourceUploadForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ("title", "description", "category", "kind", "file", "external_url")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name == "description":
                field.widget.attrs.update({"class": "form-control rounded-3", "rows": 4, "placeholder": " "})
            elif name in ("category", "kind"):
                field.widget.attrs.update({"class": "form-select rounded-3"})
            elif name == "file":
                field.widget.attrs.update({"class": "form-control rounded-3"})
            elif name == "external_url":
                field.widget.attrs.update({"class": "form-control rounded-3", "placeholder": "https://"})
            else:
                field.widget.attrs.update({"class": "form-control rounded-3", "placeholder": " "})

    def clean_file(self):
        f = self.cleaned_data.get("file")
        if f:
            validate_upload_extension(f.name, ALLOWED_LIB)
        return f


class ResourceCategoryForm(forms.ModelForm):
    class Meta:
        model = ResourceCategory
        fields = ("name", "slug")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _name, field in self.fields.items():
            field.widget.attrs.update({"class": "form-control rounded-3", "placeholder": " "})
