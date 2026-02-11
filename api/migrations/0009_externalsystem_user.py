# Generated migration for adding user field to ExternalSystem

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def create_default_user(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    if not User.objects.filter(username='admin').exists():
        User.objects.create_user(
            username='admin',
            email='admin@wesend.com',
            password='admin123',
            is_staff=True,
            is_superuser=True
        )

def assign_default_user(apps, schema_editor):
    ExternalSystem = apps.get_model('api', 'ExternalSystem')
    User = apps.get_model('auth', 'User')
    default_user = User.objects.filter(username='admin').first()
    if default_user:
        ExternalSystem.objects.filter(user__isnull=True).update(user=default_user)


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('api', '0008_externalsystem_endpoints_delete_externalendpoint'),
    ]

    operations = [
        migrations.RunPython(create_default_user),
        migrations.AddField(
            model_name='externalsystem',
            name='user',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name='external_systems', to=settings.AUTH_USER_MODEL),
        ),
        migrations.RunPython(assign_default_user),
        migrations.AlterField(
            model_name='externalsystem',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='external_systems', to=settings.AUTH_USER_MODEL),
        ),
    ]
