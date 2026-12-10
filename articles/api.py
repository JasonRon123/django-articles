import json

from django.http import JsonResponse
from django.urls import reverse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods

from .forms import ArticleForm
from .models import Article


def serialize(article):
    return {
        "id": article.pk,
        "title": article.title,
        "body": article.body,
        "created_at": article.created_at.isoformat(),
        "updated_at": article.updated_at.isoformat(),
    }


@ensure_csrf_cookie
@require_http_methods(["GET", "HEAD", "POST"])
def article_collection(request):
    if request.method in ("GET", "HEAD"):
        return JsonResponse({"articles": [serialize(article) for article in Article.objects.all()]})
    return save_article(request)


@require_http_methods(["GET", "HEAD", "PUT", "PATCH"])
def article_item(request, pk):
    article = Article.objects.filter(pk=pk).first()
    if article is None:
        return JsonResponse({"error": "Статья не найдена."}, status=404)
    if request.method in ("GET", "HEAD"):
        return JsonResponse(serialize(article))
    return save_article(request, article)


def save_article(request, article=None):
    if request.content_type != "application/json":
        return JsonResponse({"error": "Ожидается application/json."}, status=415)

    try:
        payload = json.loads(request.body)
    except (ValueError, RecursionError):
        return JsonResponse({"error": "Некорректный JSON."}, status=400)

    fields = ArticleForm.Meta.fields
    if not isinstance(payload, dict) or not payload:
        return JsonResponse({"error": "Передайте объект с полями title и/или body."}, status=400)
    if any(field not in fields or not isinstance(value, str) for field, value in payload.items()):
        return JsonResponse({"error": "Допустимы только строковые поля title и body."}, status=400)
    try:
        for value in payload.values():
            value.encode("utf-8")
    except UnicodeEncodeError:
        return JsonResponse({"error": "Текст должен быть корректным Unicode."}, status=400)

    data = payload
    if request.method == "PATCH":
        data = {field: payload.get(field, getattr(article, field)) for field in fields}
    form = ArticleForm(data=data, instance=article)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)

    if article is None:
        saved = form.save()
        url = reverse("api-article", args=[saved.pk])
        return JsonResponse(serialize(saved), status=201, headers={"Location": url})

    saved = form.save(commit=False)
    saved.save(update_fields=[*payload, "updated_at"])
    saved.refresh_from_db()
    return JsonResponse(serialize(saved))
