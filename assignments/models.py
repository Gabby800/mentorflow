from django.conf import settings
from django.db import models


def assignment_upload_to(instance, filename):
    return f"assignments/{instance.student_id}/{filename}"


class AssignmentRequest(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="assignment_requests"
    )
    title = models.CharField(max_length=200)
    question = models.TextField()
    file = models.FileField(upload_to=assignment_upload_to, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_closed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class AssignmentResponse(models.Model):
    request = models.ForeignKey(
        AssignmentRequest, on_delete=models.CASCADE, related_name="responses"
    )
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
