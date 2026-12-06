# UniProjects — Система выбора тем итоговых студенческих проектов (Вариант № 21)

Веб-приложение на Django для публикации тем курсовых и дипломных проектов преподавателями и подачи заявок студентами.

* **Рабочий сайт (Production):** https://pythonanywhere.com
* **Панель администратора:** https://pythonanywhere.com

---

## Схема базы данных (ER-диаграмма)

## Схема базы данных (ER-диаграмма)

```mermaid
erDiagram
    Admin ||--o{ Category : manages
    Admin ||--o{ Topic : moderates
    Teacher ||--o{ Topic : creates
    Category ||--o{ Topic : contains
    Student ||--o{ Application : submits
    Topic ||--o{ Application : receives

    Admin {
        int id PK
        string username
        boolean is_superuser
    }
    Teacher {
        int id PK
        string username
        string full_name
        string department
    }
    Student {
        int id PK
        string username
        string full_name
        string group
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


---

## Тестовые аккаунты для проверки на защите

| Роль в системе | Логин (`username`) | Пароль | Права и возможности |
| :--- | :--- | :--- | :--- |
| **Администратор (Admin)** | `admin` | `admin` | Полное управление всеми таблицами через `/admin/` |
| **Преподаватель (Teacher)** | `teacher1` | `pass12345` | Создание/редактирование/архивация тем, утверждение заявок |
| **Студент 1 (Student)** | `student1` | `pass12345` | Поиск тем, подача и отзыв заявок, просмотр статусов |
| **Студент 2 (Student)** | `student2` | `pass12345` | Проверка ограничения лимита мест на тему |

---

## Сценарий проверки бизнес-правил
1. **Преподаватель (`teacher1`)** публикует тему с лимитом `max_students = 1`.
2. **Студент 1 (`student1`)** и **Студент 2 (`student2`)** подают заявки на эту тему.
3. **Преподаватель** утверждает **Студента 1** (`status = approved`).
4. **Проверка лимита мест:** при попытке утвердить **Студента 2** на ту же тему сервер отклоняет действие с ошибкой о достижении лимита.
5. **Проверка «1 студент = 1 тема»:** при попытке **Студента 1** подать заявку на другую свободную тему сервер блокирует действие с сообщением, что тема уже закреплена.
