from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from .forms import RecordForm
from .models import Record


def owned(request):
    return Record.objects.filter(owner=request.user)


@login_required
@require_http_methods(["GET"])
def index(request):
    query = request.GET.get("q", "").strip()[:200]
    records = owned(request).filter(title__icontains=query).order_by("-pk")
    page = Paginator(records, 25).get_page(request.GET.get("page"))
    return render(request, "index.html", {"page": page, "q": query})


@login_required
@require_http_methods(["GET", "POST"])
def create(request):
    form = RecordForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        record = form.save(commit=False)
        record.owner = request.user
        record.save()
        return redirect("detail", pk=record.pk)
    return render(request, "form.html", {"form": form, "editing": False})


@login_required
@require_http_methods(["GET"])
def detail(request, pk):
    record = get_object_or_404(owned(request), pk=pk)
    return render(request, "detail.html", {"record": record})


@login_required
@require_http_methods(["GET", "POST"])
def edit(request, pk):
    record = get_object_or_404(owned(request), pk=pk)
    form = RecordForm(request.POST if request.method == "POST" else None, instance=record)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("detail", pk=record.pk)
    return render(request, "form.html", {"form": form, "editing": True})


@login_required
@require_http_methods(["GET", "POST"])
def delete(request, pk):
    record = get_object_or_404(owned(request), pk=pk)
    if request.method == "POST":
        record.delete()
        return redirect("index")
    return render(request, "delete.html", {"record": record})
