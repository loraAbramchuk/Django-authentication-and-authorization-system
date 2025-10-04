from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth.models import AnonymousUser
import jwt
from django.utils import timezone
from project import settings
from .models import User, Session

class AuthMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.path.startswith('/admin/'):
            return

        request.user = AnonymousUser()
     
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if auth_header:
            parts = auth_header.split()
            if len(parts) == 2 and parts[0].lower() == 'bearer':
                token = parts[1]
                try:
                    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
                    user = User.objects.get(id=payload['user_id'], is_active=True)
                    request.user = user
                    return
                except (jwt.ExpiredSignatureError, jwt.DecodeError, User.DoesNotExist):
                    pass