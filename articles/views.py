from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_safe

from .forms import ArticleForm
from .models import Article


@require_safe
def article_list(request):
    return render(request, "articles/list.html", {"articles": Article.objects.all()})


@require_http_methods(["GET", "HEAD", "POST"])
def article_create(request):
    return article_form(request)


@require_http_methods(["GET", "HEAD", "POST"])
def article_edit(request, pk):
    return article_form(request, get_object_or_404(Article, pk=pk))


def article_form(request, article=None):
    data = request.POST if request.method == "POST" else None
    form = ArticleForm(data=data, instance=article)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        return redirect(f"{reverse('article-list')}#article-{saved.pk}")

    return render(request, "articles/form.html", {"form": form, "article": article})
