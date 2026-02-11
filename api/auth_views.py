from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from api.models import UserProfile, BusinessProfile, AuthToken
import secrets

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    username = request.data.get('username')
    email = request.data.get('email')
    password = request.data.get('password')
    first_name = request.data.get('first_name', '')
    last_name = request.data.get('last_name', '')
    
    if not username or not email or not password:
        return Response({'error': 'Username, email and password are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)
    
    if User.objects.filter(email=email).exists():
        return Response({'error': 'Email already exists'}, status=status.HTTP_400_BAD_REQUEST)
    
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name
    )
    
    UserProfile.objects.create(
        user=user,
        business_name=f"{first_name}'s Business" if first_name else "My Business"
    )
    
    BusinessProfile.objects.create(
        user=user,
        name=f"{first_name}'s Business" if first_name else "My Business",
        mobile="",
        location="",
        description="WhatsApp Business Platform"
    )
    
    token_str = secrets.token_hex(32)
    AuthToken.objects.create(token=token_str, user=user, user_email=email, is_active=True)
    
    return Response({
        'token': token_str,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name
        }
    }, status=status.HTTP_201_CREATED)

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response({'error': 'Username and password are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user_exists = User.objects.filter(username=username).exists()
        if not user_exists:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
    except Exception as e:
        return Response({'error': f'Database error: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    user = authenticate(username=username, password=password)
    
    if user:
        auth_token = AuthToken.objects.filter(user=user, is_active=True).first()
        if not auth_token:
            token_str = secrets.token_hex(32)
            auth_token = AuthToken.objects.create(token=token_str, user=user, user_email=user.email, is_active=True)
        
        return Response({
            'token': auth_token.token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        })
    else:
        return Response({'error': 'Invalid password'}, status=status.HTTP_401_UNAUTHORIZED)
