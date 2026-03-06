import requests

def test_public_jobs():
    url = "http://localhost:8000/api/jobs/"
    try:
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Success! Public access is enabled.")
            print(f"Data: {response.json()[:2]} (truncated)")
        else:
            print(f"Failed. Error: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_public_jobs()
