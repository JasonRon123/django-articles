from django import forms

from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "body"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Введите заголовок"}),
            "body": forms.Textarea(attrs={"rows": 9, "placeholder": "Напишите текст статьи"}),
        }
