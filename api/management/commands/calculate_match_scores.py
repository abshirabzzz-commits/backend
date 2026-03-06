from django.core.management.base import BaseCommand
from api.models import Application, UserProfile
from api.utils.resume_processor import match_skills_in_text, extract_text_from_resume, extract_skills
import re

class Command(BaseCommand):
    help = 'Calculates and backfills match_score for all existing applications'

    def split_skills(self, s):
        return [skill.strip().lower() for skill in re.split(r'[,/\n]', s) if skill.strip()]

    def handle(self, *args, **options):
        applications = Application.objects.all()
        count = 0
        updated = 0

        for app in applications:
            count += 1
            user = app.applicant
            job = app.job

            # 1. Extract raw text from resume if available
            resume_text = ""
            if app.resume:
                try:
                    resume_text = extract_text_from_resume(app.resume)
                except Exception as e:
                    self.stderr.write(self.style.WARNING(f"Resume text extraction failed for app {app.id}: {e}"))

            # 2. Get required skills and user profile skills
            required_skills_str = job.required_skills or ""
            profile_skills_str = ""
            if hasattr(user, 'profile'):
                profile_skills_str = user.profile.skills or ""

            required_skills_list = self.split_skills(required_skills_str)
            profile_skills_list = self.split_skills(profile_skills_str)
            
            # 3. Find matches!
            # Check matches in raw resume text
            matches_in_text = match_skills_in_text(resume_text, required_skills_list)
            matches_in_text_list = self.split_skills(matches_in_text)
            
            # Combine matches from raw text and profile skills
            all_matches = set(matches_in_text_list)
            for skill in required_skills_list:
                if skill in profile_skills_list:
                    all_matches.add(skill)
            
            # 4. Calculate Score
            match_score = 0.0
            if required_skills_list:
                match_score = (len(all_matches) / len(required_skills_list)) * 100
                
            shared_skills = ", ".join(sorted(list(all_matches)))
            
            self.stdout.write(f"App {app.id} - Job requires: {required_skills_str} | User has: {profile_skills_str}")
            self.stdout.write(f"           Calculated matches: {shared_skills} ({match_score}%) | Old score: {app.match_score}%")
            
            # Update only if score is 0.0 or different
            if app.match_score != match_score or app.shared_skills != shared_skills:
                app.match_score = match_score
                app.shared_skills = shared_skills
                app.save()
                updated += 1
                self.stdout.write(self.style.SUCCESS(f'Updated app {app.id} ({user.username} for {job.title}): Score {match_score:.1f}%'))
            else:
                self.stdout.write(f'Skipped app {app.id} (already up to date)')

        self.stdout.write(self.style.SUCCESS(f'Successfully processed {count} applications, updated {updated}'))
