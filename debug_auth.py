import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hirenest_backend.settings')
django.setup()

from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
import time

def run_debug():
    print("--- Starting Auth Debug ---")
    ts = int(time.time())
    email = f"debug_user_{ts}@example.com"
    password = "debug_password_123"

    print(f"1. Creating User via Model directly: {email}")
    try:
        user = User.objects.create_user(username=email, email=email, password=password)
        print("   User created successfully.")
        print(f"   is_active: {user.is_active}")
        print(f"   password hash: {user.password[:10]}...")
    except Exception as e:
        print(f"   FAILED to create user: {e}")
        return

    print("\n2. Testing authenticate() function")
    user_auth = authenticate(username=email, password=password)
    if user_auth:
        print("   authenticate() SUCCESS. User is valid.")
    else:
        print("   authenticate() FAILED. Credentials rejected.")

    print("\n3. Testing Login API via Django Test Client")
    client = APIClient()
    response = client.post('/api/token/', {'username': email, 'password': password}, format='json')
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        print("   Login API SUCCESS.")
    else:
        if hasattr(response, 'data'):
            print(f"   Login API FAILED: {response.data}")
        else:
            print(f"   Login API FAILED (No Data): {response.content}")

    print("\n4. Testing Register API via Django Test Client")
    new_email = f"api_user_{ts}@example.com"
    print(f"   Registering: {new_email}")
    response = client.post('/api/register/', {'username': new_email, 'email': new_email, 'password': password}, format='json')
    print(f"   Register Status: {response.status_code}")
    if response.status_code == 201:
        print("   Register API SUCCESS.")
        # Try logging in immediately
        print("   Attempting Immediate Login...")
        response = client.post('/api/token/', {'username': new_email, 'password': password}, format='json')
        print(f"   Immediate Login Status: {response.status_code}")
        if response.status_code == 200:
            print("   Immediate Login SUCCESS.")
        else:
            if hasattr(response, 'data'):
                print(f"   Immediate Login FAILED: {response.data}")
            else:
                print(f"   Immediate Login FAILED (No Data): {response.content}")

if __name__ == "__main__":
    run_debug()
