import urllib.request
import json
import urllib.error
import time

PROXY_URL = "http://localhost:3000/api"

def register(email, password):
    url = f"{PROXY_URL}/register/"
    headers = {'Content-Type': 'application/json'}
    data = {
        "username": email,
        "email": email,
        "password": password
    }
    
    print(f"Registering user: '{email}'")
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req) as response:
            print(f"Registration Status: {response.getcode()}")
            resp_json = json.loads(response.read().decode('utf-8'))
            print(f"Returned Username: '{resp_json.get('username')}'")
            return True
    except urllib.error.HTTPError as e:
        print(f"Registration Failed: {e.code}")
        print(f"Reason: {e.read().decode('utf-8')}")
        return False

def login(email, password):
    url = f"{PROXY_URL}/token/"
    headers = {'Content-Type': 'application/json'}
    data = {
        "username": email,
        "password": password
    }
    
    print(f"Logging in user: '{email}'")
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req) as response:
            print(f"Login Status: {response.getcode()}")
            return True
    except urllib.error.HTTPError as e:
        print(f"Login Failed: {e.code}")
        print(f"Reason: {e.read().decode('utf-8')}")
        return False

if __name__ == "__main__":
    ts = int(time.time())
    # Test case: Email with spaces
    email_with_spaces = f"  space_user_{ts}@example.com  "
    password = "strongpassword123"
    
    print("--- Testing Whitespace Mismatch ---")
    if register(email_with_spaces, password):
        # time.sleep(1)
        if login(email_with_spaces, password):
            print("Login SUCCESS (Both had spaces).")
        else:
            print("Login FAILED (Whitespace issue confirmed).")
            # Try logging in WITHOUT spaces
            print("Attempting login WITHOUT spaces...")
            if login(email_with_spaces.strip(), password):
                print("Login WITHOUT spaces SUCCESS. (Confirmed DB stripped spaces)")
