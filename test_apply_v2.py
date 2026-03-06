import os
import django
import sys

# Setup Django
sys.path.append(r'D:\Resume Screener\resume-screener\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hirenest_backend.settings')
django.setup()

from api.models import JobPosting, Application, User, UserProfile
from api.utils.resume_processor import split_skills

def test_apply_v2():
    print("--- Test Application Submission v2 (Fallback & Multi-Delimiter) ---")
    
    # 1. Get/Create User
    user, _ = User.objects.get_or_create(username='test_seeker_v2', email='seeker_v2@test.com')
    profile, _ = UserProfile.objects.get_or_create(user=user)
    # Testing multiple delimiters in profile too
    profile.skills = "Python / Django\nReact"
    profile.save()
    
    # 2. Create Job with EMPTY required_skills but skills in requirements (with multiple delimiters)
    job = JobPosting.objects.create(
        recruiter=user,
        title="Fallback & Multi-Delimiter Tester",
        required_skills="", # EMPTY
        requirements="Python / Django, React\nTypeScript", # 4 skills
        status='open'
    )

    print(f"Applying for Job ID: {job.id}")
    print(f"Requirements text: {repr(job.requirements)}")
    print(f"Applicant Skills text: {repr(profile.skills)}")

    # SIMULATE THE LOGIC IN views.py (using the fallback)
    required_skills_str = job.required_skills or job.requirements or ""
    required_skills_list = split_skills(required_skills_str)
    profile_skills_list = split_skills(profile.skills)
    
    print(f"Parsed Required Skills: {required_skills_list}")
    print(f"Parsed Applicant Skills: {profile_skills_list}")

    req_set = set(required_skills_list)
    profile_set = set(profile_skills_list)
    
    # Matches
    all_matches = req_set.intersection(profile_set)
    print(f"All Matches: {all_matches}")
    
    match_score = 0
    if req_set:
        score_float = (len(all_matches) / len(req_set)) * 100
        match_score = int(round(score_float))
    
    print(f"Calculated Score: {match_score}%")
    
    # Create Application
    app = Application.objects.create(
        job=job,
        applicant=user,
        match_score=match_score,
        shared_skills=", ".join(sorted(list(all_matches)))
    )
    
    print(f"Submitted Application ID: {app.id}")
    print(f"Stored Match Score: {app.match_score}")
    
    # Expected: req_set has 4, profile_set has 3 matches. (3/4)*100 = 75%
    if app.match_score == 75:
        print("SUCCESS: 75% match calculated correctly with fallback and multi-delimiters!")
    else:
        print(f"FAILURE: Expected 75%, got {app.match_score}%")

if __name__ == "__main__":
    test_apply_v2()
