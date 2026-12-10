# Редакция

Учебный мини-сервис для просмотра, создания и редактирования статей. Использует Django 5.2 LTS, Python 3.10+ и SQLite. Веб-формы и JSON API работают с одной базой данных.

## Запуск

Выполните эти команды в PowerShell из папки проекта.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Откройте [список статей](http://127.0.0.1:8000/articles).

| Страница | Адрес |
| --- | --- |
| Список статей | `/articles` |
| Новая статья | `/articles/create` |
| Редактирование | `/articles/<id>/edit` |

Заголовок и текст обязательны. Список отсортирован от новых статей к старым. Сервис рассчитан на локальную работу, создание и редактирование доступны без учётной записи.

## JSON API

| Метод | Адрес | Действие |
| --- | --- | --- |
| `GET` | `/api/articles` | Получить список в поле `articles` |
| `POST` | `/api/articles` | Создать статью и получить `201 Created` |
| `GET` | `/api/articles/<id>` | Получить статью |
| `PUT` | `/api/articles/<id>` | Заменить заголовок и текст |
| `PATCH` | `/api/articles/<id>` | Изменить переданные поля |

Для записи передавайте JSON с полями `title` и `body`. Максимальная длина заголовка составляет 160 символов, текста — 20 000 символов. Сначала получите CSRF-cookie на странице списка API, затем отправьте её вместе с заголовком `X-CSRFToken`.

```powershell
$base = 'http://127.0.0.1:8000'
Invoke-RestMethod "$base/api/articles" -SessionVariable articleSession
$csrf = ($articleSession.Cookies.GetCookies([uri]$base) | Where-Object Name -eq 'csrftoken').Value
$headers = @{'X-CSRFToken' = $csrf}
$article = Invoke-RestMethod "$base/api/articles" -Method Post `
    -WebSession $articleSession -Headers $headers -ContentType 'application/json; charset=utf-8' `
    -Body (@{title = 'Первая статья'; body = 'Текст публикации.'} | ConvertTo-Json -Compress)
Invoke-RestMethod "$base/api/articles/$($article.id)" -Method Patch `
    -WebSession $articleSession -Headers $headers -ContentType 'application/json; charset=utf-8' `
    -Body (@{title = 'Новый заголовок'} | ConvertTo-Json -Compress)
```
