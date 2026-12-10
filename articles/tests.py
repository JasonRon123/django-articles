from django.test import Client, TestCase

from .models import Article


class ArticleWorkflowTests(TestCase):
    def test_create_in_browser_and_edit_through_api(self):
        client = Client(enforce_csrf_checks=True)
        self.assertContains(client.get("/articles"), "Здесь пока нет статей")
        self.assertEqual(client.get("/articles/create").status_code, 200)
        csrf = client.cookies["csrftoken"].value
        response = client.post(
            "/articles/create", {"title": "Первая статья", "body": "Исходный текст"},
            headers={"X-CSRFToken": csrf},
        )
        article = Article.objects.get()
        self.assertRedirects(response, f"/articles#article-{article.pk}")

        api_url = f"/api/articles/{article.pk}"
        response = client.patch(
            api_url, {"title": "Новый заголовок"}, content_type="application/json",
            headers={"X-CSRFToken": csrf},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["body"], "Исходный текст")
        self.assertContains(client.get("/articles"), "Новый заголовок")

    def test_create_through_api_and_edit_in_browser(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.get("/api/articles").json(), {"articles": []})
        csrf = client.cookies["csrftoken"].value
        response = client.post(
            "/api/articles", {"title": "Статья API", "body": "Текст API"},
            content_type="application/json", headers={"X-CSRFToken": csrf},
        )
        self.assertEqual(response.status_code, 201)
        article_id = response.json()["id"]
        edit_url = f"/articles/{article_id}/edit"
        self.assertContains(client.get(edit_url), "Текст API")
        response = client.post(
            edit_url, {"title": "Статья API", "body": "Текст изменён"},
            headers={"X-CSRFToken": csrf},
        )
        self.assertRedirects(response, f"/articles#article-{article_id}")
        self.assertEqual(client.get(f"/api/articles/{article_id}").json()["body"], "Текст изменён")

    def test_api_rejects_invalid_fields_and_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        url = "/api/articles"
        self.assertEqual(client.post(url, {}, content_type="application/json").status_code, 403)
        client.get(url)
        for payload in ({"title": "   ", "body": "Текст"}, {"title": 42, "body": "Текст"}):
            with self.subTest(payload=payload):
                response = client.post(
                    url, payload, content_type="application/json",
                    headers={"X-CSRFToken": client.cookies["csrftoken"].value},
                )
                self.assertEqual(response.status_code, 400)
        self.assertFalse(Article.objects.exists())
        self.assertEqual(client.get("/api/articles/1").status_code, 404)
        self.assertEqual(client.get("/articles/1/edit").status_code, 404)
