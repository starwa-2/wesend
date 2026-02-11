from rest_framework import serializers
from .models import Broadcast, MessageLog, BusinessProfile, PlateformTemplate, Appointment, ExternalSystem

class MessageLogSerializer(serializers.ModelSerializer):
    broadcast_name = serializers.ReadOnlyField(source='broadcast.campaign_name')
    broadcast_scheduled_date = serializers.ReadOnlyField(source='broadcast.scheduled_date')
    broadcast_scheduled_time = serializers.ReadOnlyField(source='broadcast.scheduled_time')
    
    class Meta:
        model = MessageLog
        fields = '__all__'



class BroadcastSerializer(serializers.ModelSerializer):
    logs = MessageLogSerializer(many=True, read_only=True)
    
    class Meta:
        model = Broadcast
        fields = '__all__'

class BusinessProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessProfile
        fields = '__all__'
        read_only_fields = ['user']

class PlateformTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlateformTemplate
        fields = '__all__'

class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

class ExternalSystemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalSystem
        fields = '__all__'
        extra_kwargs = {
            'api_key': {'write_only': True},
            'auth_token': {'write_only': True},
        }

