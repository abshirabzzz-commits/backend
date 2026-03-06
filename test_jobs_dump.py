import os
import django
import sys
import json

sys.path.append('d:/Resume Screener/resume-screener/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hirenest_backend.settings')
django.setup()

from api.models import JobPosting

jobs = JobPosting.objects.filter(is_active=True)
data = []
for j in jobs:
    data.append({
        'id': j.id,
        'title': j.title,
        'recruiter': j.recruiter.username if j.recruiter else None,
        'company': j.company.name if j.company else None,
        'required_skills': j.required_skills,
    })

with open('d:/Resume Screener/test_jobs.json', 'w') as f:
    json.dump(data, f, indent=2)
