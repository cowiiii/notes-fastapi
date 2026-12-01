# Заметки на FastAPI

Лабораторные работы по курсу «Технологии сетевого взаимодействия».
Иван Горбачев, М7О-506С-22.

Команды запуска выполняются из корня репозитория.

## ЛР2. JSON-файл

```bash
docker build -t notes-lab2 ./lab2
docker run --rm -p 127.0.0.1:8122:8000 -v notes-lab2:/app/data notes-lab2
```

Откройте [Swagger UI](http://127.0.0.1:8122/docs). Файл `notes.json` хранится в томе `notes-lab2`.

## ЛР3. SQLite

```bash
docker build -t notes-lab3 ./lab3
docker run --rm -p 127.0.0.1:8123:8000 -v notes-lab3:/app/data notes-lab3
```

Откройте [Swagger UI](http://127.0.0.1:8123/docs). База `notes.db` хранится в томе `notes-lab3`.

## ЛР4. MongoDB

```bash
docker compose -f lab4/compose.yaml up --build
```

Compose сначала проверит готовность MongoDB, затем запустит FastAPI. Данные MongoDB хранятся в отдельном томе Docker.
Откройте [Swagger UI](http://127.0.0.1:8124/docs).

Чтобы остановить оба контейнера, выполните `docker compose -f lab4/compose.yaml down`. Том с данными сохранится.

## Проверка в Swagger

1. В Swagger UI раскройте `POST /`, нажмите **Try it out** и отправьте `{"title":"Покупки","text":"Купить яблоки и чай."}`. Ответ `201` содержит номер заметки в поле `id`.
2. Проверьте список через `GET /`, затем запросите созданную заметку через `GET /{note_id}`. Оба запроса вернут `200`.
3. Повторите `POST /` с пустым `title`. Сервер вернёт `422`.
4. В ЛР3 и ЛР4 выполните `PUT /{note_id}` с тем же номером и новыми значениями `title` и `text`. Сервер вернёт `200` и обновлённую заметку с прежним `id`.
5. Удалите заметку через `DELETE /{note_id}`. Сервер вернёт `204`, а следующий `GET /{note_id}` вернёт `404`.
