from django.core.management.base import BaseCommand
from api.models import ExternalSystem
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token

class Command(BaseCommand):
    help = 'Check all external systems and their endpoints'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== USERS & TOKENS ==='))
        for user in User.objects.all():
            token = Token.objects.filter(user=user).first()
            self.stdout.write(f'User: {user.username} (ID: {user.id})')
            self.stdout.write(f'  Token: {token.key if token else "NO TOKEN"}')
        
        self.stdout.write(self.style.SUCCESS('\n=== EXTERNAL SYSTEMS ==='))
        for system in ExternalSystem.objects.all():
            self.stdout.write(f'\nSystem: {system.name} (ID: {system.id})')
            self.stdout.write(f'  User: {system.user.username if system.user else "NO USER"}')
            self.stdout.write(f'  Type: {system.system_type}')
            self.stdout.write(f'  Base URL: {system.base_url}')
            self.stdout.write(f'  Active: {system.is_active}')
            
            if system.endpoints:
                self.stdout.write(f'  Endpoints ({len(system.endpoints)}):')
                for idx, endpoint in enumerate(system.endpoints):
                    self.stdout.write(f'    [{idx}] {endpoint.get("endpoint_name", "Unnamed")}')
                    self.stdout.write(f'        Path: {endpoint.get("endpoint_path", "N/A")}')
                    self.stdout.write(f'        Active: {endpoint.get("is_active", False)}')
            else:
                self.stdout.write('  No endpoints configured')
