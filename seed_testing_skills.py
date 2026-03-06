from api.models import JobPosting, UserProfile

# Give all jobs some required skills
jobs = JobPosting.objects.all()
for job in jobs:
    if not job.required_skills:
        job.required_skills = "React, Node.js, TypeScript, Next.js, Django, Python"
        job.save()

# Give all seekers some skills
profiles = UserProfile.objects.filter(role='job_seeker')
for profile in profiles:
    if not profile.skills:
        profile.skills = "React, HTML, CSS, JavaScript, Node.js"
        profile.save()
