import bcrypt
import jwt
import uuid
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import User, Role, UserRole, Resource, Permission, Session

@csrf_exempt
def register(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    form_data = request.POST

    first_name = form_data.get('first_name')
    last_name = form_data.get('last_name')
    email = form_data.get('email')
    password = form_data.get('password')
    password_repeat = form_data.get('password_repeat')

    if not first_name or not last_name or not email or not password or not password_repeat:
        return JsonResponse({'error': 'Missing required fields'}, status=400)

    if password != password_repeat:
        return JsonResponse({'error': 'Passwords do not match'}, status=400)

    if User.objects.filter(email=email).exists():
        return JsonResponse({'error': 'Email already registered'}, status=409)

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    user = User.objects.create(
        first_name=first_name,
        last_name=last_name,
        email=email,
        password=hashed,
    )

    try:
        role = Role.objects.get(name='user')
        UserRole.objects.create(user=user, role=role)
    except Role.DoesNotExist:
        pass

    return JsonResponse({'status': 'registered', 'user_id': user.id}, status=201)

@csrf_exempt
def login(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    form_data = request.POST
    email = form_data.get('email')
    password = form_data.get('password')

    if not email or not password:
        return JsonResponse({'error': 'Email and password required'}, status=400)

    try:
        user = User.objects.get(email=email, is_active=True)
    except User.DoesNotExist:
        return JsonResponse({'error': 'Invalid credentials'}, status=401)

    if not bcrypt.checkpw(password.encode(), user.password.encode()):
        return JsonResponse({'error': 'Invalid credentials'}, status=401)

    payload = {
        'user_id': user.id,
        'iat': int(timezone.now().timestamp())
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

    response = JsonResponse({'token': token})

    return response

@csrf_exempt
def logout(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    session_id = request.COOKIES.get('sessionid')
    if session_id:
        Session.objects.filter(session_id=session_id).delete()

    response = JsonResponse({'status': 'logged_out'})
    response.delete_cookie('sessionid')
    return response


@csrf_exempt
def me(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    user = getattr(request, 'user', None)
    if not user:
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    data = {
        'id': user.id,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'email': user.email,
        'is_active': user.is_active,
        'created_at': user.created_at,
        'updated_at': user.updated_at,
    }
    return JsonResponse({'user': data})


@csrf_exempt
def update_me(request):
    if request.method not in ['PUT', 'PATCH', 'POST']:
        # Разрешим и POST для простоты тестирования формами
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    user = getattr(request, 'user', None)
    if not user:
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    data = request.POST
    first_name = data.get('first_name')
    last_name = data.get('last_name')

    if first_name is not None:
        user.first_name = first_name
    if last_name is not None:
        user.last_name = last_name

    user.save()
    return JsonResponse({'status': 'updated'})


@csrf_exempt
def delete_me(request):
    if request.method != 'DELETE':
        # Разрешим и POST, чтобы было легче дергать из форм без спец-инструментов
        if request.method != 'POST':
            return JsonResponse({'error': 'Method not allowed'}, status=405)

    user = getattr(request, 'user', None)
    if not user:
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    user.is_active = False
    user.save()

    session_id = request.COOKIES.get('sessionid')
    if session_id:
        Session.objects.filter(session_id=session_id).delete()
    response = JsonResponse({'status': 'deleted_and_logged_out'})
    response.delete_cookie('sessionid')
    return response

def is_admin(user):
    try:
        admin_role = Role.objects.get(name='admin')
        return UserRole.objects.filter(user=user, role=admin_role).exists()
    except Role.DoesNotExist:
        return False


@csrf_exempt
def roles_api(request):
    user = getattr(request, 'user', None)
    if not user:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    if not is_admin(user):
        return JsonResponse({'error': 'Forbidden'}, status=403)

    if request.method == 'GET':
        roles = list(Role.objects.values('id', 'name'))
        return JsonResponse({'roles': roles})
    elif request.method == 'POST':
        name = request.POST.get('name')
        if not name:
            return JsonResponse({'error': 'name required'}, status=400)
        role, created = Role.objects.get_or_create(name=name)
        return JsonResponse({'id': role.id, 'name': role.name, 'created': created}, status=201 if created else 200)
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def resources_api(request):
    user = getattr(request, 'user', None)
    if not user:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    if not is_admin(user):
        return JsonResponse({'error': 'Forbidden'}, status=403)

    if request.method == 'GET':
        resources = list(Resource.objects.values('id', 'name'))
        return JsonResponse({'resources': resources})
    elif request.method == 'POST':
        name = request.POST.get('name')
        if not name:
            return JsonResponse({'error': 'name required'}, status=400)
        res, created = Resource.objects.get_or_create(name=name)
        return JsonResponse({'id': res.id, 'name': res.name, 'created': created}, status=201 if created else 200)
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def permissions_api(request):
    user = getattr(request, 'user', None)
    if not user:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    if not is_admin(user):
        return JsonResponse({'error': 'Forbidden'}, status=403)

    if request.method == 'GET':
        perms = list(Permission.objects.values())
        return JsonResponse({'permissions': perms})
    elif request.method == 'POST':
        role_id = request.POST.get('role_id')
        resource_id = request.POST.get('resource_id')
        if not role_id or not resource_id:
            return JsonResponse({'error': 'role_id and resource_id required'}, status=400)

        flags = {}
        flag_names = [
            'can_read', 'can_read_all',
            'can_create',
            'can_update', 'can_update_all',
            'can_delete', 'can_delete_all'
        ]
        for f in flag_names:
            v = request.POST.get(f)
            if v is not None:
                if v in ['1', 'true', 'True', 'on']:
                    flags[f] = True
                else:
                    flags[f] = False

        perm, created = Permission.objects.update_or_create(
            role_id=int(role_id),
            resource_id=int(resource_id),
            defaults=flags
        )
        return JsonResponse({'id': perm.id, 'created': created}, status=201 if created else 200)
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)

@csrf_exempt
def permission_detail(request, perm_id):
    user = getattr(request, 'user', None)
    if not user:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    if not is_admin(user):
        return JsonResponse({'error': 'Forbidden'}, status=403)

    try:
        perm = Permission.objects.get(id=perm_id)
    except Permission.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    if request.method == 'DELETE':
        perm.delete()
        return JsonResponse({'status': 'deleted'})
    elif request.method == 'PUT' or request.method == 'POST':
        flags = {}
        flag_names = [
            'can_read', 'can_read_all',
            'can_create',
            'can_update', 'can_update_all',
            'can_delete', 'can_delete_all'
        ]
        for f in flag_names:
            v = request.POST.get(f)
            if v is not None:
                if v in ['1', 'true', 'True', 'on']:
                    flags[f] = True
                else:
                    flags[f] = False

        for k, v in flags.items():
            setattr(perm, k, v)
        perm.save()
        return JsonResponse({'status': 'updated'})
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)