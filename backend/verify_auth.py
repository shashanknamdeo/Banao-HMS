import os
import django
import datetime
import sys
import requests

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import authenticate
from users.models import User
from doctors.models import Doctor
from patients.models import Patient

def run_verify_auth():
    print("--- HMS Authentication Verification (Email/Password) ---")
    
    # 1. Setup Test Data
    print("[1/2] Creating test credentials...")
    User.objects.all().delete()
    
    email = "test.doctor@hms.com"
    password = "secure_password_123"
    
    user = User.objects.create_user(
        username="test_doc", # required field
        email=email,
        password=password,
        role='DOCTOR'
    )
    
    # 2. Verify Login Logic
    print("[2/2] Testing Email-based authentication...")
    authenticated_user = authenticate(username=email, password=password)
    
    if authenticated_user:
        print(f"PASS: Successfully authenticated user: {authenticated_user.email}")
    else:
        print("FAIL: Failed to authenticate user with Email")

    # Double check if old username login still works (it shouldn't as USERNAME_FIELD is email)
    old_auth = authenticate(username="test_doc", password=password)
    if not old_auth:
        print("PASS: Verified that username-based login is correctly disabled.")
    else:
        print("WARN: Username-based login still works.")

    print("\n--- Auth Verification Complete ---")

if __name__ == "__main__":
    run_verify_auth()
