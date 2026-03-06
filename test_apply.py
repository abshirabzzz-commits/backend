import os
import django
import sys

# Setup Django
sys.path.append(r'D:\Resume Screener\resume-screener\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hirenest_backend.settings')
django.setup()

from api.models import JobPosting, Application, User, UserProfile
from api.utils.resume_processor import split_skills

def test_apply():
    print("--- Test Application Submission ---")
    
    # 1. Get/Create User
    user, _ = User.objects.get_or_create(username='test_seeker', email='seeker@test.com')
    profile, _ = UserProfile.objects.get_or_create(user=user)
    profile.skills = "Python, Django, React"
    profile.save()
    
    # 2. Find Job 5 (Senior Python Developer with skills)
    try:
        job = JobPosting.objects.get(id=5)
    except JobPosting.DoesNotExist:
        job = JobPosting.objects.create(
            recruiter=user, # Doesn't matter for this test
            title="Senior Python Developer",
            required_skills="Python, Django, React, TypeScript",
            status='open'
        )

    print(f"Applying for Job: {job.title} (ID: {job.id})")
    print(f"Required Skills: {job.required_skills}")
    print(f"Applicant Skills: {profile.skills}")

    # SIMULATE THE LOGIC IN views.py
    required_skills_list = split_skills(job.required_skills)
    profile_skills_list = split_skills(profile.skills)
    
    req_set = set(required_skills_list)
    profile_set = set(profile_skills_list)
    
    # Matches (profile intersection)
    all_matches = req_set.intersection(profile_set)
    print(f"All Matches: {all_matches}")
    
    match_score = 0
    if req_set:
        score_float = (len(all_matches) / len(req_set)) * 100
        match_score = int(round(score_float))
    
    print(f"Calculated Score: {match_score}")
    
    # Create Application
    # We'll do it via the API logic (manual save)
    app = Application.objects.create(
        job=job,
        applicant=user,
        match_score=match_score,
        shared_skills=", ".join(sorted(list(all_matches)))
    )
    
    print(f"Submitted Application ID: {app.id}")
    print(f"Stored Match Score: {app.match_score}")
    
    if app.match_score == 75: # 3 matches out of 4: python, django, react
        print("SUCCESS: 75% match calculated correctly!")
    else:
        print(f"FAILURE: Expected 75%, got {app.match_score}")

if __name__ == "__main__":
    test_apply()
