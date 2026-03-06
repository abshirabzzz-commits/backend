import requests

url = 'http://localhost:8000/api/register/'
data = {
    'username': 'test@example.com',
    'email': 'test@example.com',
    'password': 'password123',
    'role': 'job_seeker'
}

# First attempt - should succeed (201)
print("Attempt 1:")
response = requests.post(url, json=data)
print(response.status_code)
print(response.text)

# Second attempt - should fail (400) because user exists
print("\nAttempt 2:")
response = requests.post(url, json=data)
print(response.status_code)
print(response.text)
