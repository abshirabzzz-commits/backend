import urllib.request
import json
import urllib.error
import time

PROXY_URL = "http://localhost:3000/api"

def register():
    url = f"{PROXY_URL}/register/"
    headers = {'Content-Type': 'application/json'}
    # Frontend sends username as email
    ts = int(time.time())
    email_mixed = f"Frontend_Sim_{ts}@Example.com"
    data = {
        "username": email_mixed,
        "email": email_mixed,
        "password": "strongpassword123"
    }
    
    print(f"Registering user: {data['username']}...")
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req) as response:
            print(f"Registration Status: {response.getcode()}")
            print(f"Registration Response: {response.read().decode('utf-8')}")
            return email_mixed
    except urllib.error.HTTPError as e:
        print(f"Registration Failed: {e.code}")
        print(f"Reason: {e.read().decode('utf-8')}")
        return None

def login(email):
    url = f"{PROXY_URL}/token/"
    # Simulate valid headers
    headers = {
        'Content-Type': 'application/json'
    }
    # TRY TO LOGIN WITH LOWERCASE EMAIL
    email_lower = email.lower()
    print(f"Logging in with LOWERCASE: {email_lower} (Registered as: {email})")
    
    data = {
        "username": email_lower,
        "password": "strongpassword123"
    }
    
    print(f"Logging in user: {data['username']}...")
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req) as response:
            print(f"Login Status: {response.getcode()}")
            resp_data = json.loads(response.read().decode('utf-8'))
            print(f"Login Success! Token: {resp_data.get('access')[:20]}...")
    except urllib.error.HTTPError as e:
        print(f"Login Failed: {e.code}")
        print(f"Reason: {e.read().decode('utf-8')}")

if __name__ == "__main__":
    email = register()
    if email:
        # time.sleep(1) 
        login(email)
