from django.core.management.base import BaseCommand
from api.models import ExternalSystem, ExternalEndpoint


class Command(BaseCommand):
    help = 'Setup BillQ integration with default configuration'

    def handle(self, *args, **options):
        # Create or get BillQ system
        system, created = ExternalSystem.objects.get_or_create(
            name='BillQ',
            defaults={
                'system_type': 'billing',
                'base_url': 'https://apidemo.billq.co.in',
                'api_key': '',
                'auth_token': '',
                'is_active': True
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created ExternalSystem: {system.name}'))
        else:
            self.stdout.write(self.style.WARNING(f'ExternalSystem already exists: {system.name}'))
        
        # Create Customers endpoint
        endpoint, created = ExternalEndpoint.objects.get_or_create(
            system=system,
            endpoint_name='Customers',
            defaults={
                'endpoint_path': '/api/ledgers',
                'field_mapping': {},
                'response_format': 'auto',
                'show_in_sidebar': True,
                'sidebar_label': 'Customers',
                'sidebar_icon': 'Users',
                'is_active': True
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created ExternalEndpoint: {endpoint.endpoint_name}'))
        else:
            self.stdout.write(self.style.WARNING(f'ExternalEndpoint already exists: {endpoint.endpoint_name}'))
        
        self.stdout.write(self.style.SUCCESS('\nBillQ integration setup complete!'))
        self.stdout.write(self.style.SUCCESS(f'  System ID: {system.id}'))
        self.stdout.write(self.style.SUCCESS(f'  Endpoint ID: {endpoint.id}'))
        self.stdout.write(self.style.SUCCESS('\nYou can now visit the Customers tab to see data from BillQ.'))
