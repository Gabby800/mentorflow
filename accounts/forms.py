from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordResetForm,
    SetPasswordForm,
)
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import User


def _style_control(widget, extra=None):
    attrs = {"class": "form-control rounded-3", "placeholder": " "}
    if extra:
        attrs.update(extra)
    widget.attrs.update(attrs)


class StudentRegistrationForm(forms.ModelForm):
    full_name = forms.CharField(max_length=150, label="Full name")
    phone = forms.CharField(max_length=30, required=False)
    school = forms.CharField(max_length=255, required=False)
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm password", widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ("email",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            w = field.widget
            if isinstance(w, forms.EmailInput):
                _style_control(w, {"autocomplete": "email"})
            elif isinstance(w, forms.PasswordInput):
                _style_control(w, {"autocomplete": "new-password"})
            elif isinstance(w, forms.TextInput):
                _style_control(w)

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean_password2(self):
        p1 = self.cleaned_data.get("password1")
        p2 = self.cleaned_data.get("password2")
        if p1 and p2 and p1 != p2:
            raise ValidationError("Passwords do not match.")
        validate_password(p2, User(email=self.cleaned_data.get("email", "dummy@x.com")))
        return p2

    def save(self, commit=True):
        data = self.cleaned_data
        email = data["email"]
        username = email[:150]
        user = User(
            username=username,
            email=email,
            phone=data.get("phone") or "",
            school=data.get("school") or "",
            role=User.Role.STUDENT,
        )
        fn = data["full_name"].strip().split(" ", 1)
        user.first_name = fn[0][:150] if fn else ""
        user.last_name = fn[1][:150] if len(fn) > 1 else ""
        user.set_password(data["password2"])
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    full_name = forms.CharField(max_length=150)

    class Meta:
        model = User
        fields = ("phone", "school", "avatar")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["full_name"].initial = self.instance.get_full_name() or ""
        _style_control(self.fields["full_name"].widget)
        _style_control(self.fields["phone"].widget, {"autocomplete": "tel"})
        _style_control(self.fields["school"].widget)
        self.fields["avatar"].widget.attrs.update({"class": "form-control rounded-3"})

    def save(self, commit=True):
        user = super().save(commit=False)
        full = self.cleaned_data.get("full_name", "")
        parts = full.strip().split(" ", 1)
        user.first_name = parts[0][:150] if parts else ""
        user.last_name = parts[1][:150] if len(parts) > 1 else ""
        if commit:
            user.save()
        return user


class EmailLoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style_control(self.fields["username"].widget, {"autocomplete": "email"})
        _style_control(self.fields["password"].widget, {"autocomplete": "current-password"})


class MgPasswordResetForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update(
            {"class": "form-control rounded-3", "placeholder": " ", "autocomplete": "email"}
        )


class MgSetPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _name, field in self.fields.items():
            _style_control(field.widget, {"autocomplete": "new-password"})


def validate_upload_extension(filename, allowed):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in allowed:
        raise ValidationError(f"File type .{ext or '?'} is not allowed.")
