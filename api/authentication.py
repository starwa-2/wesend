from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth.models import User
from .models import AuthToken


class CustomTokenAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header or not auth_header.startswith('Token '):
            return None
        
        token = auth_header.split(' ')[1]
        
        try:
            auth_token = AuthToken.objects.select_related('user').get(token=token, is_active=True)
            if auth_token.user:
                return (auth_token.user, None)
            return None
        except AuthToken.DoesNotExist:
            return None
