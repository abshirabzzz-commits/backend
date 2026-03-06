from api.models import Application
apps = Application.objects.all()
for a in apps:
    print(f"ID {a.id}: Applicant {a.applicant.username}, Job {a.job.title}, Score {a.match_score}, Shared {a.shared_skills}")
