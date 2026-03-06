import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

try:
    # We will simulate a logged-in user or just check the fields directly using the django shell
    pass
except Exception as e:
    print(e)
