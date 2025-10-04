from django.http import JsonResponse
from accounts.utils import check_access

def notes_view(request):
    user = getattr(request, 'user', None)
    if not user:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    if not check_access(user, 'notes', 'read', owner_id=None):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    return JsonResponse({'notes': ['Note 1', 'Note 2']})

def tags_view(request):
    user = getattr(request, 'user', None)
    if not user:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    if not check_access(user, 'tags', 'read', owner_id=None):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    return JsonResponse({'tags': ['tag-python', 'tag-django']})