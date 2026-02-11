import os
import django
import time
from datetime import datetime
import pytz
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'wesend_backend.settings')

# Monkeypatch mssql-django to support SQL Server 2025 (v17) if needed
try:
    from mssql.base import DatabaseWrapper
    DatabaseWrapper._sql_server_versions[17] = 2025
except ImportError:
    pass

django.setup()

import requests
from api.models import Broadcast, MessageLog

def send_whatsapp_message(phone, template_name):
    token = "2bafcc82f1814cff9831a1f5378349733dcccdf167de52d36d06f32774621afff8aecbb5bac7aac38b0bdab678db1356c09192a5dcecefab51432146807a4c6d"
    url = f"https://backend.askeva.io/v1/message/send-message?token={token}"
    
    # Ensure phone number is in correct format (remove plus, spaces)
    clean_phone = "".join(filter(str.isdigit, phone))
    
    payload = {
        "to": clean_phone,
        "type": "template",
        "template": {
            "language": {
                "policy": "deterministic",
                "code": "en"
            },
            "name": template_name
        }
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200, response.text
    except Exception as e:
        return False, str(e)

def run_scheduler():
    IST = pytz.timezone('Asia/Kolkata')
    print(f"[{datetime.now(IST).strftime('%H:%M:%S')}] Scheduler started (Timezone: Asia/Kolkata). Checking for scheduled broadcasts every 5 seconds...")
    while True:
        try:
            # Get current time in IST
            now_ist = datetime.now(IST)
            current_date = now_ist.date()
            current_time = now_ist.time()

            # Find scheduled broadcasts whose time has come
            scheduled_broadcasts = Broadcast.objects.filter(
                status='scheduled'
            )
            
            pending_count = scheduled_broadcasts.count()
            print(f"\r[{now_ist.strftime('%H:%M:%S')}] Active | Pending: {pending_count} broadcasts", end="", flush=True)

            for broadcast in scheduled_broadcasts:
                should_send = False
                if broadcast.scheduled_date < current_date:
                    should_send = True
                elif broadcast.scheduled_date == current_date:
                    if broadcast.scheduled_time <= current_time:
                        should_send = True
                
                if should_send:
                    print(f"\n[{now_ist.strftime('%Y-%m-%d %H:%M:%S')}] Triggering broadcast: {broadcast.campaign_name} (ID: {broadcast.id})")
                    
                    # Update broadcast status to processing
                    broadcast.status = 'sent'
                    broadcast.save()
                    
                    # Get pending logs
                    logs = MessageLog.objects.filter(broadcast=broadcast, status='pending')
                    
                    for log in logs:
                        if not broadcast.sandbox_mode:
                            success, error = send_whatsapp_message(log.customer_phone, log.template_name or broadcast.template_id)
                        else:
                            success, error = True, "Sandbox Mode"
                        
                        log.status = 'sent' if success else 'failed'

                        log.sent_time = now_ist
                        if not success:
                            log.error_message = error
                        log.save()
                        print(f"  - Message to {log.customer_phone}: {log.status}")
                    
                    print(f"[{now_ist.strftime('%H:%M:%S')}] Broadcast {broadcast.campaign_name} processed successfully.")



        except Exception as e:
            print(f"Error in scheduler: {e}")
        
        time.sleep(5)

if __name__ == "__main__":
    run_scheduler()
