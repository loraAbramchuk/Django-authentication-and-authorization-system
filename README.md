# Система аутентификации и авторизации

## Описание проекта

Backend-приложение с собственной системой аутентификации и авторизации, реализованной на Django + PostgreSQL. Система не использует встроенные возможности фреймворка "из коробки", а реализует собственную схему управления доступом к ресурсам.

## Архитектура системы

### Схема базы данных

#### Основные таблицы:

1. **User** - пользователи системы
   - `id` - первичный ключ
   - `first_name` - имя
   - `last_name` - фамилия  
   - `email` - email (уникальный)
   - `password` - хешированный пароль (bcrypt)
   - `is_active` - статус активности (для мягкого удаления)
   - `created_at` - дата создания
   - `updated_at` - дата обновления

2. **Role** - роли пользователей
   - `id` - первичный ключ
   - `name` - название роли (admin, manager, user, guest)

3. **UserRole** - связь пользователей с ролями
   - `user_id` - ссылка на User
   - `role_id` - ссылка на Role

4. **Resource** - ресурсы системы
   - `id` - первичный ключ
   - `name` - название ресурса (users, notes, tags, access_rules)

5. **Permission** - правила доступа
   - `role_id` - ссылка на Role
   - `resource_id` - ссылка на Resource
   - `can_read` - может читать свои объекты
   - `can_read_all` - может читать все объекты
   - `can_create` - может создавать
   - `can_update` - может обновлять свои объекты
   - `can_update_all` - может обновлять все объекты
   - `can_delete` - может удалять свои объекты
   - `can_delete_all` - может удалять все объекты

6. **Session** - сессии пользователей (опционально)
   - `user_id` - ссылка на User
   - `session_id` - уникальный идентификатор сессии
   - `expires_at` - время истечения сессии

### Логика разграничения прав

Система использует двухуровневую модель доступа:

1. **Полный доступ** (`*_all` флаги) - пользователь может выполнять действие над любыми объектами ресурса
2. **Ограниченный доступ** (без `_all`) - пользователь может выполнять действие только над объектами, которые он создал (проверка по `owner_id`)

Приоритет проверки:
1. Сначала проверяется наличие `*_all` права
2. Если `*_all` нет, проверяется обычное право + соответствие `owner_id`

## Функциональность

### 1. Взаимодействие с пользователем

#### Регистрация
- **Эндпоинт:** `POST /accounts/register`
- **Параметры:** first_name, last_name, email, password, password_repeat
- **Ответ:** 201 - успешная регистрация, 400 - ошибка валидации, 409 - email уже существует

#### Логин
- **Эндпоинт:** `POST /accounts/login`
- **Параметры:** email, password
- **Ответ:** JWT токен для последующей аутентификации
- **Опционально:** `?session=1` для создания cookie-сессии

#### Логаут
- **Эндпоинт:** `POST /accounts/logout`
- **Функция:** Очищает cookie-сессию (если была создана)

#### Получение профиля
- **Эндпоинт:** `GET /accounts/me`
- **Требует:** JWT токен в заголовке Authorization
- **Ответ:** Данные текущего пользователя

#### Обновление профиля
- **Эндпоинт:** `POST/PUT/PATCH /accounts/me/update`
- **Параметры:** first_name, last_name
- **Требует:** JWT токен

#### Мягкое удаление аккаунта
- **Эндпоинт:** `DELETE/POST /accounts/me/delete`
- **Функция:** Устанавливает `is_active=False`, выполняет логаут
- **Результат:** Пользователь не может больше залогиниться

### 2. Система разграничения прав доступа

#### Аутентификация
- **JWT токены:** Основной способ аутентификации
- **Cookie-сессии:** Опциональный способ (при `?session=1` в логине)
- **Middleware:** Автоматически определяет пользователя из заголовка `Authorization: Bearer <token>`

#### Авторизация
- **Проверка прав:** Через функцию `check_access(user, resource, action, owner_id)`
- **Ошибки доступа:**
  - 401 Unauthorized - пользователь не аутентифицирован
  - 403 Forbidden - пользователь аутентифицирован, но нет прав на ресурс

#### Admin API для управления ACL

**Роли:**
- `GET /accounts/acl/roles` - список всех ролей
- `POST /accounts/acl/roles` - создание новой роли (name)

**Ресурсы:**
- `GET /accounts/acl/resources` - список всех ресурсов
- `POST /accounts/acl/resources` - создание нового ресурса (name)

**Права доступа:**
- `GET /accounts/acl/permissions` - список всех правил
- `POST /accounts/acl/permissions` - создание/обновление правила
  - Параметры: role_id, resource_id, can_read, can_read_all, can_create, can_update, can_update_all, can_delete, can_delete_all
- `PUT/POST /accounts/acl/permissions/<id>` - обновление конкретного правила
- `DELETE /accounts/acl/permissions/<id>` - удаление правила

*Все Admin API эндпоинты доступны только пользователям с ролью "admin"*

### 3. Mock-бизнес-объекты

#### Заметки
- **Эндпоинт:** `GET /api/notes/`
- **Проверка прав:** `check_access(user, 'notes', 'read')`
- **Ответ:** Список заметок (заглушка)

#### Теги
- **Эндпоинт:** `GET /api/tags/`
- **Проверка прав:** `check_access(user, 'tags', 'read')`
- **Ответ:** Список тегов (заглушка)

## Установка и запуск

### Требования
- Python 3.8+
- PostgreSQL
- Django 5.2+
- Зависимости: bcrypt, PyJWT, psycopg2-binary

### Быстрый старт

1. **Клонируйте репозиторий:**
```bash
git clone https://github.com/YOUR_USERNAME/django-auth-system.git
cd django-auth-system
```

2. **Создайте виртуальное окружение:**
```bash
python -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate
```

3. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

4. **Настройте переменные окружения:**
Создайте файл `.env`:
```bash
SECRET_KEY=your-very-secret-key-here
DB_NAME=testauth_db
DB_USER=postgres
DB_PASS=your-password
DB_HOST=localhost
DB_PORT=5432
```

5. **Примените миграции:**
```bash
python manage.py migrate
```

6. **Создайте тестовые данные** (см. раздел "Тестовые данные")

7. **Создайте суперпользователя Django:**
```bash
python manage.py createsuperuser
```

8. **Запустите сервер:**
```bash
python manage.py runserver
```

Подробная инструкция в файле [SETUP.md](SETUP.md)

## Тестовые данные

### Роли
- `admin` - полный доступ ко всем ресурсам
- `manager` - расширенные права
- `user` - базовые права пользователя
- `guest` - ограниченные права

### Ресурсы
- `users` - управление пользователями
- `notes` - заметки пользователей
- `tags` - теги для заметок
- `access_rules` - правила доступа

### Права по умолчанию

**Admin (роль 1):**
- Все флаги `True` для всех ресурсов

**User (роль 3):**
- `notes`: can_read, can_create, can_update, can_delete (только свои)
- `tags`: can_read

**Guest (роль 4):**
- `tags`: can_read

## Структура проекта

```
TestAuth/
├── accounts/                 # Приложение аутентификации
│   ├── models.py            # Модели User, Role, Permission и др.
│   ├── views.py             # API эндпоинты
│   ├── utils.py             # Функции проверки прав
│   ├── middleware.py        # JWT middleware
│   ├── admin.py             # Регистрация в Django админке
│   └── urls.py              # Маршруты accounts
├── main/                    # Приложение с mock-ресурсами
│   ├── views.py             # Mock-вью для notes/tags
│   └── urls.py              # Маршруты API
├── project/                 # Настройки проекта
│   ├── settings.py          # Конфигурация Django
│   └── urls.py              # Главные маршруты
└── manage.py                # Django management script
```

## Безопасность

- **Пароли:** Хешируются с помощью bcrypt
- **JWT токены:** Подписываются секретным ключом
- **CSRF:** Отключен для API эндпоинтов (включить для продакшна)
- **Валидация:** Проверка всех входных данных
- **Мягкое удаление:** Пользователи деактивируются, а не удаляются

