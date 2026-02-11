from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BroadcastViewSet, MessageLogViewSet, BusinessProfileViewSet, PlateformTemplateViewSet, AppointmentViewSet, ExternalSystemViewSet, column_preferences, audience_endpoint_config
from .auth_views import register, login

router = DefaultRouter()
router.register(r'broadcasts', BroadcastViewSet)
router.register(r'message-logs', MessageLogViewSet)
router.register(r'profile', BusinessProfileViewSet, basename='profile')
router.register(r'v1/templates', PlateformTemplateViewSet)
router.register(r'appointments', AppointmentViewSet)
router.register(r'external-systems', ExternalSystemViewSet, basename='externalsystem')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', register, name='register'),
    path('auth/login/', login, name='login'),
    path('column-preferences/', column_preferences, name='column_preferences'),
    path('audience-endpoint-config/', audience_endpoint_config, name='audience_endpoint_config'),
]
