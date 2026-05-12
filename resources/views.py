import mimetypes

from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from accounts.models import User

from .forms import ResourceCategoryForm, ResourceUploadForm
from .models import Resource, ResourceCategory


def staff_check(user):
    return user.is_authenticated and (user.is_staff or user.role in (User.Role.ADMIN, User.Role.TEACHER))


class ResourceListView(ListView):
    model = Resource
    template_name = "resources/list.html"
    context_object_name = "resources"
    paginate_by = 12

    def get_queryset(self):
        qs = Resource.objects.select_related("category", "uploaded_by")
        q = self.request.GET.get("q", "").strip()
        cat = self.request.GET.get("category", "").strip()
        kind = self.request.GET.get("kind", "").strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        if cat:
            qs = qs.filter(category__slug=cat)
        if kind:
            qs = qs.filter(kind=kind)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = ResourceCategory.objects.all()
        ctx["resource_kinds"] = Resource.Kind.choices
        return ctx


class ResourceDetailView(DetailView):
    model = Resource
    template_name = "resources/detail.html"
    context_object_name = "resource"


def resource_download(request, pk):
    r = get_object_or_404(Resource, pk=pk)
    if not r.file:
        raise Http404()
    Resource.objects.filter(pk=r.pk).update(download_count=r.download_count + 1)
    r.refresh_from_db()
    content_type, _ = mimetypes.guess_type(r.file.name)
    return FileResponse(r.file.open("rb"), as_attachment=True, filename=r.file.name.split("/")[-1])


class ResourceUploadView(UserPassesTestMixin, CreateView):
    model = Resource
    form_class = ResourceUploadForm
    template_name = "resources/upload.html"
    success_url = reverse_lazy("resources:list")

    def test_func(self):
        return staff_check(self.request.user)

    def form_valid(self, form):
        form.instance.uploaded_by = self.request.user
        messages.success(self.request, "Resource published.")
        return super().form_valid(form)


class CategoryCreateView(UserPassesTestMixin, CreateView):
    model = ResourceCategory
    form_class = ResourceCategoryForm
    template_name = "resources/category_form.html"
    success_url = reverse_lazy("resources:list")

    def test_func(self):
        return staff_check(self.request.user)
