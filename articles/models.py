from django.db import models


class Article(models.Model):
    title = models.CharField("Заголовок", max_length=160)
    body = models.TextField("Текст статьи", max_length=20_000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return self.title
