# UniProjects — Система выбора тем итоговых студенческих проектов (Вариант № 21)

Веб-приложение на Django для публикации тем курсовых и дипломных проектов преподавателями и подачи заявок студентами.

* **Рабочий сайт (Production):** https://pythonanywhere.com
* **Панель администратора:** https://pythonanywhere.com

---

## Схема базы данных (ER-диаграмма)

```mermaid
erDiagram
    User ||--|| Profile : "имеет профиль (1:1)"
    User ||--o{ Topic : "преподаватель создает (1:N)"
    Category ||--o{ Topic : "направление (1:N)"
    User ||--o{ Application : "студент подает (1:N)"
    Topic ||--o{ Application : "тема получает (1:N)"

    User {
        int id PK
        string username "Логин (admin, teacher1, student1...)"
        string first_name "Имя"
        string last_name "Фамилия"
        boolean is_staff "Доступ в админ-панель (Admin)"
    }
    Profile {
        int id PK
        int user_id FK
        string role "Роль: student | teacher"
        string group_or_dept "Группа студента / Кафедра"
    }
    Category {
        int id PK
        string name "Направление (Web, AI, Mobile)"
    }
    Topic {
        int id PK
        int category_id FK
        int teacher_id FK
        string title "Название темы"
        text description "Описание и требования"
        int max_students "Лимит студентов"
        boolean is_archived "В архиве"
    }
    Application {
        int id PK
        int student_id FK
        int topic_id FK
        text motivation "Сопроводительное письмо"
        string status "pending | approved | rejected | cancelled"
        datetime created_at "Дата подачи"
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
