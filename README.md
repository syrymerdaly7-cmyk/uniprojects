# UniProjects — Система выбора тем итоговых студенческих проектов (Вариант № 21)

Веб-приложение на Django для публикации тем курсовых/дипломных проектов преподавателями и подачи заявок студентами.

## Схема базы данных (ER-диаграмма)
```mermaid
erDiagram
    User ||--|| Profile : has
    User ||--o{ Topic : creates
    Category ||--o{ Topic : categorizes
    User ||--o{ Application : submits
    Topic ||--o{ Application : receives

    Profile {
        int id PK
        string role
        string group_or_dept
    }
    Category {
        int id PK
        string name
    }
    Topic {
        int id PK
        string title
        text description
        int max_students
        boolean is_archived
    }
    Application {
        int id PK
        text motivation
        string status
        datetime created_at
    }
```

## Установка и запуск локально
1. Клонировать репозиторий и создать виртуальное окружение:
   `python -m venv venv`
2. Активировать окружение и установить зависимости:
   `pip install -r requirements.txt`
3. Создать файл `.env` с переменными `SECRET_KEY` и `DEBUG=True`.
4. Применить миграции и запустить сервер:
   `python manage.py migrate`
   `python manage.py runserver`

## Роли пользователей
* **Преподаватель (`teacher`)** — создает, редактирует и архивирует темы, указывает лимит студентов, утверждает или отклоняет заявки.
* **Студент (`student`)** — ищет и фильтрует темы, подает и отзывает заявки, отслеживает статус в личном кабинете.

## Сценарий проверки на защите
1. Преподаватель создает тему с лимитом `max_students = 1`.
2. Студент 1 и Студент 2 подают заявки на эту тему.
3. Преподаватель утверждает Студента 1.
4. **Проверка ограничения лимита:** при попытке утвердить Студента 2 сервер отклоняет действие с ошибкой о достижении лимита.
5. **Проверка ограничения на 1 тему:** при попытке Студента 1 подать заявку на любую другую тему сервер блокирует действие с сообщением, что тема уже закреплена.
