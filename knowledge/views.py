from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from accounts.models import User

from .forms import KnowledgeEntryForm
from .models import KnowledgeCategory, KnowledgeEntry


def staff_check(user):
    return user.is_authenticated and (user.is_staff or user.role in (User.Role.ADMIN, User.Role.TEACHER))


class KnowledgeListView(ListView):
    model = KnowledgeEntry
    template_name = "knowledge/list.html"
    context_object_name = "entries"
    paginate_by = 15

    def get_queryset(self):
        qs = KnowledgeEntry.objects.select_related("category", "author")
        q = self.request.GET.get("q", "").strip()
        sub = self.request.GET.get("subject", "").strip()
        if q:
            qs = qs.filter(Q(question__icontains=q) | Q(answer__icontains=q) | Q(topic__icontains=q))
        if sub:
            qs = qs.filter(subject__iexact=sub)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["subjects"] = (
            KnowledgeEntry.objects.order_by("subject").values_list("subject", flat=True).distinct()[:50]
        )
        return ctx


class KnowledgeDetailView(DetailView):
    model = KnowledgeEntry
    template_name = "knowledge/detail.html"
    context_object_name = "entry"


class KnowledgeCreateView(UserPassesTestMixin, CreateView):
    model = KnowledgeEntry
    form_class = KnowledgeEntryForm
    template_name = "knowledge/form.html"
    success_url = reverse_lazy("knowledge:list")

    def test_func(self):
        return staff_check(self.request.user)

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "Q&A published.")
        return super().form_valid(form)


def toggle_bookmark(request, pk):
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    entry = get_object_or_404(KnowledgeEntry, pk=pk)
    if entry.bookmarks.filter(pk=request.user.pk).exists():
        entry.bookmarks.remove(request.user)
        messages.info(request, "Bookmark removed.")
    else:
        entry.bookmarks.add(request.user)
        messages.success(request, "Saved to bookmarks.")
    return redirect("knowledge:detail", pk=pk)
