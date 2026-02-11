from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action, api_view
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.utils import timezone
from django.contrib.auth.models import User
from .models import Broadcast, MessageLog, BusinessProfile, PlateformTemplate, Appointment, ExternalSystem, ColumnPreference, AudienceEndpointConfig
from .serializers import BroadcastSerializer, MessageLogSerializer, BusinessProfileSerializer, PlateformTemplateSerializer, AppointmentSerializer, ExternalSystemSerializer
from .external_connector import get_all_customers_from_external_systems, ExternalSystemConnector


class BroadcastViewSet(viewsets.ModelViewSet):
    queryset = Broadcast.objects.all().order_by('-created_at')
    serializer_class = BroadcastSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Broadcast.objects.filter(user=self.request.user).order_by('-created_at')

    def send_whatsapp(self, phone, template_name):
        import requests
        token = "2bafcc82f1814cff9831a1f5378349733dcccdf167de52d36d06f32774621afff8aecbb5bac7aac38b0bdab678db1356c09192a5dcecefab51432146807a4c6d"
        url = f"https://backend.askeva.io/v1/message/send-message?token={token}"
        clean_phone = "".join(filter(str.isdigit, phone))
        payload = {
            "to": clean_phone,
            "type": "template",
            "template": {
                "language": {"policy": "deterministic", "code": "en"},
                "name": template_name
            }
        }
        try:
            response = requests.post(url, json=payload, timeout=10)
            return response.status_code == 200, response.text
        except Exception as e:
            return False, str(e)

    def create(self, request, *args, **kwargs):
        data = request.data
        selected_customers = data.get('selected_customers', [])
        template_name = data.get('template_id', 'Default Template')
        schedule_type = data.get('schedule_type', 'now')
        
        # Determine status based on schedule_type
        broadcast_status = 'sent' if schedule_type == 'now' else 'scheduled'
        
        # Get authenticated user
        user = self.request.user
        
        # 1. Create the Broadcast record 
        broadcast = Broadcast.objects.create(
            user=user,
            campaign_name=data.get('campaign_name'),
            template_id=data.get('template_id'),
            outlets=str(data.get('outlets', [])),
            audience_type=data.get('audience_type'),
            selected_groups=str(data.get('selected_groups', [])),
            selected_customers=str(selected_customers),
            schedule_type=schedule_type,
            trigger_type=data.get('trigger_type'),
            trigger_timing=str(data.get('trigger_timing', {})),
            appointment_status=data.get('appointment_status'),
            scheduled_date=data.get('scheduled_date') if data.get('scheduled_date') else None,
            scheduled_time=data.get('scheduled_time') if data.get('scheduled_time') else None,
            sandbox_mode=data.get('sandbox_mode', True),
            status=broadcast_status
        )

        # 2. Create MessageLogs and send if immediate
        from django.utils import timezone
        now = timezone.now()
        
        for cust in selected_customers:
            if isinstance(cust, dict):
                phone = cust.get('phone', '')
                log_status = 'pending'
                error_msg = None
                
                if schedule_type == 'now':
                    if not broadcast.sandbox_mode:
                        success, error = self.send_whatsapp(phone, template_name)
                    else:
                        success, error = True, "Sandbox Mode: Not actually sent"
                    
                    log_status = 'sent' if success else 'failed'
                    error_msg = error if not success else None

                MessageLog.objects.create(

                    broadcast=broadcast,
                    customer_name=cust.get('name', 'Unknown'),
                    customer_phone=phone,
                    branch=cust.get('branch', ''),
                    template_name=template_name,
                    status=log_status,
                    sent_time=now if schedule_type == 'now' else None,
                    error_message=error_msg
                )

        serializer = self.get_serializer(broadcast)
        return Response(serializer.data, status=status.HTTP_201_CREATED)




class MessageLogViewSet(viewsets.ModelViewSet):
    queryset = MessageLog.objects.all().order_by('-created_at')
    serializer_class = MessageLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = MessageLog.objects.filter(broadcast__user=self.request.user).order_by('-created_at')
        broadcast_id = self.request.query_params.get('broadcast_id')
        if broadcast_id:
            queryset = queryset.filter(broadcast_id=broadcast_id)
        return queryset

class BusinessProfileViewSet(viewsets.ModelViewSet):
    queryset = BusinessProfile.objects.all()
    serializer_class = BusinessProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return BusinessProfile.objects.filter(user=self.request.user)

    def list(self, request, *args, **kwargs):
        profile = BusinessProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response({}, status=status.HTTP_200_OK)
        serializer = self.get_serializer(profile)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        profile = BusinessProfile.objects.filter(user=request.user).first()
        if profile:
            serializer = self.get_serializer(profile, data=request.data, partial=True)
        else:
            serializer = self.get_serializer(data=request.data)
        
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_200_OK if profile else status.HTTP_201_CREATED)

class PlateformTemplateViewSet(viewsets.ModelViewSet):
    queryset = PlateformTemplate.objects.all().order_by('-created_at')
    serializer_class = PlateformTemplateSerializer
    permission_classes = [IsAuthenticated]

class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Appointment.objects.filter(user=self.request.user)
        status_filter = self.request.query_params.get('status')
        date_filter = self.request.query_params.get('date')
        branch_filter = self.request.query_params.get('branch')
        
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if date_filter:
            queryset = queryset.filter(appointment_date=date_filter)
        if branch_filter:
            queryset = queryset.filter(branch=branch_filter)
            
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        appointment = self.get_object()
        new_status = request.data.get('status')
        
        if new_status:
            appointment.status = new_status
            
            # Update timestamp based on status
            if new_status == 'confirmed':
                appointment.confirmed_at = timezone.now()
            elif new_status == 'completed':
                appointment.completed_at = timezone.now()
            elif new_status == 'cancelled':
                appointment.cancelled_at = timezone.now()
            
            appointment.save()
            serializer = self.get_serializer(appointment)
            return Response(serializer.data)
        
        return Response({'error': 'Status is required'}, status=status.HTTP_400_BAD_REQUEST)

class ExternalSystemViewSet(viewsets.ModelViewSet):
    queryset = ExternalSystem.objects.all()
    serializer_class = ExternalSystemSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return ExternalSystem.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['get'])
    def test_connection(self, request, pk=None):
        """Test connection to external system"""
        system = self.get_object()
        
        if not system.endpoints:
            return Response({
                'success': False,
                'message': 'No endpoints configured for this system'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        endpoint_index = int(request.query_params.get('endpoint_index', 0))
        
        if endpoint_index >= len(system.endpoints):
            return Response({
                'success': False,
                'message': f'Invalid endpoint_index: {endpoint_index}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        connector = ExternalSystemConnector(system)
        endpoint = system.endpoints[endpoint_index]
        
        try:
            data = connector.fetch_data(
                endpoint['endpoint_path'], 
                endpoint.get('field_mapping', {}),
                endpoint.get('response_format', 'auto')
            )
            return Response({
                'success': True,
                'message': f'Successfully connected to {system.name}',
                'endpoint_index': endpoint_index,
                'endpoint_path': endpoint['endpoint_path'],
                'data_count': len(data),
                'payload': data
            })
        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'], permission_classes=[AllowAny])
    def fetch_endpoint_data(self, request, pk=None):
        """Fetch data from specific endpoint"""
        system = ExternalSystem.objects.filter(id=pk).first()
        if not system:
            return Response({
                'success': False,
                'message': 'System not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        endpoint_index = int(request.query_params.get('endpoint_index', 0))
        
        if not system.endpoints or endpoint_index >= len(system.endpoints):
            return Response({
                'success': False,
                'message': 'Endpoint not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        endpoint = system.endpoints[endpoint_index]
        connector = ExternalSystemConnector(system)
        
        try:
            data = connector.fetch_data(
                endpoint['endpoint_path'], 
                endpoint.get('field_mapping', {}),
                endpoint.get('response_format', 'auto')
            )
            return Response({
                'success': True,
                'data': data,
                'count': len(data)
            })
        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def all_customers(self, request):
        """Fetch customers from all active external systems"""
        customers = get_all_customers_from_external_systems()
        
        return Response({
            'customers': customers,
            'count': len(customers),
            'sources': list(set([c.get('source_system', 'Unknown') for c in customers]))
        })
    
    @action(detail=False, methods=['get'])
    def customers_by_group(self, request):
        """Fetch customers filtered by underGroup"""
        under_group = request.query_params.get('under_group', '')
        all_customers = get_all_customers_from_external_systems()
        
        if under_group:
            filtered = [c for c in all_customers if c.get('underGroup', '').upper() == under_group.upper()]
        else:
            filtered = all_customers
        
        return Response({
            'customers': filtered,
            'count': len(filtered),
            'under_group': under_group
        })

@api_view(['GET', 'POST'])
def column_preferences(request):
    """Get or save column preferences"""
    system_id = request.query_params.get('system_id') or request.data.get('system_id')
    endpoint_index = request.query_params.get('endpoint_index') or request.data.get('endpoint_index')
    
    if not system_id or not endpoint_index:
        return Response({'error': 'system_id and endpoint_index required'}, status=status.HTTP_400_BAD_REQUEST)
    
    if request.method == 'GET':
        try:
            pref = ColumnPreference.objects.get(system_id=system_id, endpoint_index=endpoint_index)
            return Response({'visible_columns': pref.visible_columns})
        except ColumnPreference.DoesNotExist:
            return Response({'visible_columns': None})
    
    elif request.method == 'POST':
        visible_columns = request.data.get('visible_columns')
        if not visible_columns:
            return Response({'error': 'visible_columns required'}, status=status.HTTP_400_BAD_REQUEST)
        
        pref, created = ColumnPreference.objects.update_or_create(
            system_id=system_id,
            endpoint_index=endpoint_index,
            defaults={'visible_columns': visible_columns}
        )
        return Response({'success': True, 'visible_columns': pref.visible_columns})

@api_view(['GET', 'POST'])
def audience_endpoint_config(request):
    """Get or save audience endpoint configuration"""
    if request.method == 'GET':
        try:
            config = AudienceEndpointConfig.objects.get(user=request.user)
            return Response({
                'system_id': config.system_id,
                'endpoint_index': config.endpoint_index
            })
        except AudienceEndpointConfig.DoesNotExist:
            return Response({'system_id': None, 'endpoint_index': None})
    
    elif request.method == 'POST':
        system_id = request.data.get('system_id')
        endpoint_index = request.data.get('endpoint_index')
        
        if system_id is None or endpoint_index is None:
            return Response({'error': 'system_id and endpoint_index required'}, status=status.HTTP_400_BAD_REQUEST)
        
        config, created = AudienceEndpointConfig.objects.update_or_create(
            user=request.user,
            defaults={'system_id': system_id, 'endpoint_index': endpoint_index}
        )
        return Response({
            'success': True,
            'system_id': config.system_id,
            'endpoint_index': config.endpoint_index
        })

