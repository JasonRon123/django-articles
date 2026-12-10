from django.urls import path

from . import api, views


urlpatterns = [
    path("articles", views.article_list, name="article-list"),
    path("articles/create", views.article_create, name="article-create"),
    path("articles/<int:pk>/edit", views.article_edit, name="article-edit"),
    path("api/articles", api.article_collection, name="api-articles"),
    path("api/articles/<int:pk>", api.article_item, name="api-article"),
]
