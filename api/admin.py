from django.contrib import admin
from .models import Broadcast, MessageLog, BusinessProfile, PlateformTemplate, Appointment, ExternalSystem

admin.site.register(Broadcast)
admin.site.register(MessageLog)
admin.site.register(BusinessProfile)
admin.site.register(PlateformTemplate)
admin.site.register(Appointment)
admin.site.register(ExternalSystem)
