import requests
from django.conf import settings

def send_appointment_notification(recipient_email, context):
    """
    Fire-and-forget trigger for the Serverless Email microservice.
    """
    url = getattr(settings, 'EMAIL_SERVICE_URL', 'http://localhost:3000/dev/send-email')
    payload = {
        "to": recipient_email,
        "subject": "Appointment Confirmation - Mini HMS",
        "template": "BOOKING_CONFIRMATION",
        "context": context
    }
    
    try:
        response = requests.post(url, json=payload, timeout=5)
        if response.status_code == 200:
            print(f"✅ Email notification (BOOKING_CONFIRMATION) triggered successfully for {recipient_email}")

            return True
        else:
            print(f"⚠️ Email service returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"[NOTIFICATION ERROR] Failed to reach email service (Timeout/Connection Issue)")
        return False

def send_welcome_email(recipient_email, username):
    """
    Sends a welcome email using the signup_welcome template.
    """
    url = getattr(settings, 'EMAIL_SERVICE_URL', 'http://localhost:3000/dev/send-email')
    payload = {
        "to": recipient_email,
        "subject": "Welcome to Mini HMS!",
        "template": "SIGNUP_WELCOME",
        "context": {"username": username}
    }
    
    try:
        response = requests.post(url, json=payload, timeout=5)
        if response.status_code == 200:
            print(f"✅ Welcome email (SIGNUP_WELCOME) triggered successfully for {recipient_email}")

        else:
            print(f"⚠️ Email service returned status {response.status_code} for {recipient_email}")
    except Exception as e:
        print(f"[NOTIFICATION ERROR] Welcome email trigger failed: {e}")


