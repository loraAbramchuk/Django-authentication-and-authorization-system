from .models import UserRole, Resource, Permission

ACTION_MAP = {
    'read': 'can_read',
    'read_all': 'can_read_all',
    'create': 'can_create',
    'update': 'can_update',
    'update_all': 'can_update_all',
    'delete': 'can_delete',
    'delete_all': 'can_delete_all',
}

def user_has_permission(user, resource_name, action):
    from .models import UserRole, Resource, Permission
    if user is None or not getattr(user, 'is_active', False):
        return False

    try:
        resource = Resource.objects.get(name=resource_name)
    except Resource.DoesNotExist:
        return False

    role_ids = UserRole.objects.filter(user=user).values_list('role', flat=True)
    rules = Permission.objects.filter(role__in=role_ids, resource=resource)

    attr = ACTION_MAP.get(action, action)
    for rule in rules:
        if getattr(rule, attr, False):
            return True
    return False


def check_access(user, resource_name, action, owner_id=None):
    """
    Приоритет:
      1) *_all -> доступ ко всем объектам ресурса
      2) * -> доступ только к своим объектам (owner_id == user.id)
    """
    if user_has_permission(user, resource_name, f'{action}_all'):
        return True

    if user_has_permission(user, resource_name, action):
        if owner_id is None:
            return True
        return int(owner_id) == int(getattr(user, 'id', -1))

    return False