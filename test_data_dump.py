import os
import django
import sys
import json

sys.path.append('d:/Resume Screener/resume-screener/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hirenest_backend.settings')
django.setup()

from api.models import Company, UserProfile, JobPosting
from django.contrib.auth.models import User

data = {
    'users': [],
    'jobs': [],
    'companies': []
}

for u in User.objects.all():
    profile = getattr(u, 'profile', None)
    data['users'].append({
        'id': u.id,
        'username': u.username,
        'role': profile.role if profile else None,
        'company': profile.company.name if profile and profile.company else None
    })

for c in Company.objects.all():
    data['companies'].append({'id': c.id, 'name': c.name})

for j in JobPosting.objects.filter(is_active=True):
    data['jobs'].append({
        'id': j.id,
        'title': j.title,
        'recruiter': j.recruiter.username if j.recruiter else None,
        'company': j.company.name if j.company else None
    })

with open('d:/Resume Screener/test_data_dump.json', 'w') as f:
    json.dump(data, f, indent=2)
