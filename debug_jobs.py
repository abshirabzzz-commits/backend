import requests
import sys

# Assume we have a token from previous debug or we need to login again. 
# For simplicity, we'll try to login as a user (needs to be created or exist).
# Or since we just want to check if the serializer crashes the server on OPTION/GET or POST.
# If the serializer is invalid, even a GET /api/jobs/ might crash if it tries to instantiate it.

BASE_URL = "http://127.0.0.1:8000/api"

def test_jobs_endpoint():
    print("Testing GET /api/jobs/ endpoint...")
    # This might fail with 401, but if serializer is broken, it might 500 before auth if DRF inspects serializers early, 
    # OR it might 500 inside the view.
    # We need a token to really hit the view code.
    
    # Login first
    login_resp = requests.post(f"{BASE_URL}/token/", json={
        "username": "testuser", 
        "password": "testpassword"
    })
    
    # If login fails (user doesn't exist), we might not be able to fully test, but let's see.
    # Note: User 'testuser' might not exist. 
    # We'll use the 'admin' user if known, or just check if the server is responsive.
    
    print(f"Login Status: {login_resp.status_code}")
    
    headers = {}
    if login_resp.status_code == 200:
        token = login_resp.json()['access']
        headers = {'Authorization': f'Bearer {token}'}

    try:
        response = requests.get(f"{BASE_URL}/jobs/", headers=headers)
        print(f"Jobs Status Code: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_jobs_endpoint()
