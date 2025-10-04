# Быстрый старт

## 1. Клонирование репозитория
```bash
git clone https://github.com/YOUR_USERNAME/django-auth-system.git
cd django-auth-system
```

## 2. Создание виртуального окружения
```bash
python -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate
```

## 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

## 4. Настройка переменных окружения
Создайте файл `.env` на основе `.env.example`:
```bash
cp .env.example .env
```

Отредактируйте `.env` файл:
```
SECRET_KEY=your-very-secret-key-here
DB_NAME=testauth_db
DB_USER=postgres
DB_PASS=your-password
DB_HOST=localhost
DB_PORT=5432
```

## 5. Настройка базы данных
Создайте базу данных PostgreSQL и примените миграции:
```bash
python manage.py migrate
```

## 6. Создание тестовых данных
```bash
python manage.py shell
```

Выполните в shell:
```python
from accounts.models import Role, Resource, Permission, User, UserRole
import bcrypt

# Роли
for r in ['admin', 'manager', 'user', 'guest']:
    Role.objects.get_or_create(name=r)

# Ресурсы
for res in ['users', 'notes', 'tags', 'access_rules']:
    Resource.objects.get_or_create(name=res)

admin = Role.objects.get(name='admin')
user_role = Role.objects.get(name='user')
guest_role = Role.objects.get(name='guest')

# Права admin
for res in Resource.objects.all():
    Permission.objects.update_or_create(
        role=admin, resource=res,
        defaults={
            'can_read': True, 'can_read_all': True,
            'can_create': True, 'can_update': True, 'can_update_all': True,
            'can_delete': True, 'can_delete_all': True,
        }
    )

# Права user
for name in ['notes', 'tags']:
    res = Resource.objects.get(name=name)
    flags = {'can_read': True}
    if name == 'notes':
        flags.update({'can_create': True, 'can_update': True, 'can_delete': True})
    Permission.objects.update_or_create(role=user_role, resource=res, defaults=flags)

# Права guest
res_tags = Resource.objects.get(name='tags')
Permission.objects.update_or_create(role=guest_role, resource=res_tags, defaults={'can_read': True})

# Админ-пользователь
if not User.objects.filter(email='admin@example.com').exists():
    pwd = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt()).decode()
    u = User.objects.create(first_name='Admin', last_name='User', email='admin@example.com', password=pwd)
    UserRole.objects.create(user=u, role=admin)
```

## 7. Создание суперпользователя Django
```bash
python manage.py createsuperuser
```

## 8. Запуск сервера
```bash
python manage.py runserver
```

## 9. Тестирование
- API: http://localhost:8000/api/
- Админка: http://localhost:8000/admin/
- Тестовый пользователь: admin@example.com / admin123

## Полезные команды
```bash
# Просмотр всех эндпоинтов
python manage.py show_urls

# Создание новых миграций
python manage.py makemigrations

# Применение миграций
python manage.py migrate

# Запуск тестов
python manage.py test
```
