import os
import django
import sys

# Setup Django
sys.path.append(r'D:\Resume Screener\resume-screener\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hirenest_backend.settings')
django.setup()

from api.models import JobPosting, Application, User, UserProfile
from api.utils.resume_processor import split_skills

def verify_final():
    print("--- Final Verification ---")
    
    # 1. Setup HR User
    hr_user, _ = User.objects.get_or_create(username='hr_tester', email='hr@tester.com')
    hr_profile, _ = UserProfile.objects.get_or_create(user=hr_user, role='hr')
    
    # 2. Create Job
    job = JobPosting.objects.create(
        recruiter=hr_user,
        title="Senior Python Developer",
        required_skills="Python, Django, React, TypeScript",
        status='open'
    )
    print(f"Created Job: {job.title} with skills: {job.required_skills}")
    
    # 3. Setup Candidate
    candidate, _ = User.objects.get_or_create(username='skill_tester_final', email='tester@final.com')
    candidate_profile, _ = UserProfile.objects.get_or_create(user=candidate, role='job_seeker')
    candidate_profile.skills = "Python, React"
    candidate_profile.save()
    print(f"Created Candidate: {candidate.username} with skills: {candidate_profile.skills}")
    
    # 4. Create Application (SIMULATING the perform_create logic)
    # Since we can't easily call the ViewSet directly from here without a request object,
    # we'll use the same logic we implemented.
    
    req_skills = split_skills(job.required_skills)
    profile_skills = split_skills(candidate_profile.skills)
    
    req_set = set(req_skills)
    profile_set = set(profile_skills)
    
    # Matches (intersection of profile and required)
    matches = req_set.intersection(profile_set)
    
    score_float = (len(matches) / len(req_set)) * 100
    match_score = int(round(score_float))
    
    app = Application.objects.create(
        job=job,
        applicant=candidate,
        match_score=match_score,
        shared_skills=", ".join(sorted(list(matches)))
    )
    
    print(f"Application Created: Score={app.match_score}%, Shared Skills: {app.shared_skills}")
    
    # Expected results:
    # req_set = {'python', 'django', 'react', 'typescript'} (len 4)
    # profile_set = {'python', 'react'} (len 2)
    # matches = {'python', 'react'} (len 2)
    # score = (2/4)*100 = 50%
    
    if app.match_score == 50:
        print("SUCCESS: Match score is correctly 50%!")
    else:
        print(f"FAILURE: Expected 50%, got {app.match_score}%")
        
    # Check type
    if isinstance(app.match_score, int):
        print("SUCCESS: Match score is an Integer!")
    else:
        print(f"FAILURE: Match score is {type(app.match_score)}")

if __name__ == "__main__":
    verify_final()
