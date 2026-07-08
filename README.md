# ORAS — OfficeRoutine Automation System

Система автоматизации рутинных офисных процессов (согласование документов, учёт задач, отчётность).

## Стек

- **Backend**: Python 3.11+, Flask 3.x
- **ORM**: SQLAlchemy 2.x
- **БД**: SQLite (dev) / PostgreSQL 14+ (prod)
- **Фронтенд**: Jinja2, Bootstrap 5
- **Аутентификация**: Flask-Login (SSR) + JWT (API)

## Быстрый старт

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
flask seed
flask run
```

## Структура проекта

```
app/
├── models/          # Модели данных (9 моделей)
├── routes/          # Blueprints: auth, dashboard, requests, admin, api
├── services/        # Бизнес-логика: auth, request, notification
├── templates/       # Jinja2 шаблоны (Bootstrap 5)
├── static/          # CSS/JS
├── admin_views.py   # Flask-Admin панель
├── seeds.py         # Сид-данные
├── config.py        # Конфигурация
└── __init__.py      # Фабрика приложения
```

## Тестовые пользователи

| Роль        | Email                  | Пароль       |
|-------------|------------------------|--------------|
| Администратор | admin@oras.local     | admin123     |
| Руководитель  | manager@oras.local   | manager123   |
| Сотрудник     | employee@oras.local  | employee123  |

## Роли и права

- **Сотрудник** — создание заявок, просмотр своих
- **Руководитель** — создание + согласование заявок отдела
- **Бухгалтер** — создание + согласование финансовых заявок
- **Администратор** — полный доступ, управление пользователями, типами заявок, маршрутами

## Основные функции

### Заявки
- Создание с динамической формой (типы: отпуск, командировка, закупка)
- Прикрепление файлов (PDF, DOCX, XLSX, до 20 МБ)
- Статусы: черновик → на согласовании → на доработке → одобрено / отклонено → архив
- Редактирование черновиков

### Согласование
- Линейные и параллельные маршруты
- Одобрение, отклонение, возврат на доработку с комментарием
- Автоматическое продвижение по маршруту
- Email-уведомления о смене статуса

### REST API
- `POST /api/auth/register`, `/api/auth/login`, `/api/auth/refresh`
- `GET/POST /api/requests`, `GET/PUT /api/requests/{id}`
- `POST /api/requests/{id}/submit|approve|reject|return`
- `GET /api/requests/{id}/history`, `GET /api/dashboard`

### Администрирование
- Управление пользователями (создание, редактирование, роли)
- Управление типами заявок и полями форм
- Конструктор маршрутов согласования
- Flask-Admin панель (`/flask-admin/`)

## Страницы

| URL | Описание |
|-----|----------|
| `/login`, `/register` | Вход / регистрация |
| `/dashboard` | Дашборд со статистикой |
| `/requests/new` | Создание заявки |
| `/requests/{id}` | Карточка заявки, таймлайн, комментарии |
| `/requests/{id}/edit` | Редактирование |
| `/approvals` | Заявки на согласовании |
| `/admin/*` | Администрирование |
| `/flask-admin/` | Flask-Admin панель |
