import os
import django
import sys

# Setup Django
sys.path.append(r'D:\Resume Screener\resume-screener\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hirenest_backend.settings')
django.setup()

from api.models import JobPosting, Application, User, UserProfile
from api.utils.resume_processor import split_skills

def verify():
    # 1. Test Split Skills
    skills = "Python, Django ,  React,python "
    splitted = split_skills(skills)
    print(f"Splitted skills: {splitted}")
    # Expected: ['python', 'django', 'react', 'python'] (lowercase, stripped)
    
    # 2. Test Calculation Logic (Simulated)
    req_skills = ["python", "django", "react", "typescript"]
    candidate_skills = ["python", "react", "javascript"]
    
    req_set = set(req_skills)
    profile_set = set(candidate_skills)
    
    matches = req_set.intersection(profile_set)
    print(f"Matches: {matches}") # Expected: {'python', 'react'}
    
    score_float = (len(matches) / len(req_set)) * 100
    match_score = int(round(score_float))
    print(f"Match Score: {match_score}%") # Expected: 50%
    
    # 3. Check DB
    jobs = JobPosting.objects.all()
    print(f"Total Jobs: {jobs.count()}")
    for job in jobs:
        apps = Application.objects.filter(job=job)
        print(f"Job: {job.title} | Applicants: {apps.count()}")
        for app in apps:
            print(f"  - {app.applicant.username}: Score={app.match_score}%")

if __name__ == "__main__":
    verify()
