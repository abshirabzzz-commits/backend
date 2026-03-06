import os
import django
import sys

sys.path.append('d:/Resume Screener/resume-screener/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hirenest_backend.settings')
django.setup()

from api.models import UserProfile
from django.contrib.auth.models import User

# Let's find a user, or create one
u, _ = User.objects.get_or_create(username='patch_test@example.com', email='patch_test@example.com')
p, _ = UserProfile.objects.get_or_create(user=u, role='job_seeker')

print("Before:", p.education, getattr(p, 'education', None))

# Try passing through the serializer
from api.serializers import UserProfileSerializer

serializer = UserProfileSerializer(p, data={
    'education': 'Harvard',
    'experience': 'Apple',
    'about': 'Hello World'
}, partial=True)

if serializer.is_valid():
    serializer.save()
    print("Saved. Serializer data:", serializer.data)
else:
    print("Errors:", serializer.errors)

# Fetch from DB again
p.refresh_from_db()
print("After DB Refresh:", p.education, p.experience, p.about)
