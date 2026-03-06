import re
from rest_framework import generics, permissions, viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes, parser_classes, action
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from .serializers import (
    UserSerializer, UserProfileSerializer, CompanySerializer, 
    JobPostingSerializer, ApplicationSerializer, NotificationSerializer
)
from django.contrib.auth.models import User
from .models import UserProfile, Company, JobPosting, Application, Notification
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from .utils.resume_processor import process_resume, extract_text_from_resume, match_skills_in_text, extract_skills, split_skills

# Register API
@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    authentication_classes = [] # Disable auth for registration
    serializer_class = UserSerializer

@api_view(['GET', 'PATCH'])
@parser_classes([JSONParser, MultiPartParser, FormParser])
@permission_classes([permissions.IsAuthenticated])
def user_detail_view(request):
    user = request.user
    try:
        profile = user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=user, role='job_seeker')
    
    # Ensure HR has a company
    if profile.role == 'hr':
        if not profile.company:
            company = Company.objects.create(name=user.username)
            profile.company = company
            profile.save()
        
    if request.method == 'PATCH':
        # If resume is uploaded, extract skills
        if 'resume' in request.FILES:
            try:
                extracted_skills = process_resume(request.FILES['resume'])
                if extracted_skills:
                    profile.skills = extracted_skills
                    profile.save()
            except Exception as e:
                print(f"Skill extraction failed: {e}")

        # Extract company data from request
        company_data = {}
        if 'company_name' in request.data: company_data['name'] = request.data['company_name']
        if 'company_website' in request.data: company_data['website'] = request.data['company_website']
        if 'company_location' in request.data: company_data['location'] = request.data['company_location']
        if 'company_logo' in request.FILES: company_data['logo'] = request.FILES['company_logo']

        if company_data and profile.role == 'hr':
            company = profile.company
            if not company:
                company = Company.objects.create(name=user.username)
                profile.company = company
                profile.save()
                
            for key, value in company_data.items():
                setattr(company, key, value)
            company.save()
            
        # Create a mutable copy of request data to remove company fields
        # since we handled them manually and they might fail UserProfileSerializer validation
        # (e.g., if company_logo is not a valid format for UserProfile model which doesn't have it)
        user_data = request.data.copy()
        user_data.pop('company_name', None)
        user_data.pop('company_website', None)
        user_data.pop('company_location', None)
        user_data.pop('company_logo', None)

        serializer = UserProfileSerializer(profile, data=user_data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    serializer = UserProfileSerializer(profile, context={'request': request})
    return Response(serializer.data)

class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class = CompanySerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def get_queryset(self):
        # Only return the company for the current user
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.company:
            return Company.objects.filter(id=user.profile.company.id)
        return Company.objects.none()

    def perform_create(self, serializer):
        company = serializer.save()
        user = self.request.user
        if hasattr(user, 'profile'):
            user.profile.company = company
            user.profile.save()

class JobPostingViewSet(viewsets.ModelViewSet):
    serializer_class = JobPostingSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        # HR sees their own postings, maybe in future Job Seekers see all (for applying)
        # For now, let's allow all active for Job Seekers (GET), but only CRUD for owner for others.
        # Keeping it simple: Recruiter sees only theirs for management.
        if hasattr(self.request.user, 'profile') and self.request.user.profile.role == 'hr':
             return JobPosting.objects.filter(recruiter=self.request.user)
        return JobPosting.objects.filter(is_active=True)

    def perform_create(self, serializer):
        company = None
        user = self.request.user
        if hasattr(user, 'profile'):
            company = user.profile.company
        serializer.save(recruiter=user, company=company)


class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def get_queryset(self):
        user = self.request.user
        job_id = self.request.query_params.get('job')
        
        if hasattr(user, 'profile') and user.profile.role == 'hr':
            queryset = Application.objects.filter(job__recruiter=user).order_by('-match_score')
            if job_id:
                queryset = queryset.filter(job_id=job_id)
            return queryset
            
        # Job Seekers see their own applications
        return Application.objects.filter(applicant=user)

    def perform_create(self, serializer):
        # DRF will handle 'job' as a model instance if it's in validated_data
        job = serializer.validated_data.get('job')
        user = self.request.user
        
        # Handle resume reuse if requested and no new file provided
        resume = serializer.validated_data.get('resume')
        use_profile_resume = self.request.data.get('use_profile_resume') == 'true'
        
        if not resume and use_profile_resume and hasattr(user, 'profile') and user.profile.resume:
            resume = user.profile.resume
            
        # 1. Extract raw text from resume if available
        resume_text = ""
        if resume:
            try:
                resume_text = extract_text_from_resume(resume)
            except Exception as e:
                print(f"Resume text extraction failed: {e}")

        # 2. Get required skills and user profile skills
        # Fallback to requirements if required_skills is empty
        required_skills_str = job.required_skills or job.requirements or ""
        profile_skills_str = ""
        if hasattr(user, 'profile'):
            profile_skills_str = user.profile.skills or ""

        # Use regex to split skills by comma, slash, or newline (now imported)
        required_skills_list = split_skills(required_skills_str)
        profile_skills_list = split_skills(profile_skills_str)
        
        # 3. Find matches!
        # Check matches in raw resume text
        matches_in_text = match_skills_in_text(resume_text, required_skills_list)
        matches_in_text_list = split_skills(matches_in_text)
        
        # Combine matches from raw text and profile skills
        # Ensure we use sets for unique matching
        req_set = set(required_skills_list)
        profile_set = set(profile_skills_list)
        text_match_set = set(matches_in_text_list)
        
        all_matches = text_match_set.union(req_set.intersection(profile_set))
        
        # 4. Calculate Score
        match_score = 0
        if req_set:
            # Formula: (matched / total) * 100
            score_float = (len(all_matches) / len(req_set)) * 100
            match_score = int(round(score_float))
            # Clamp to 100 just in case
            match_score = min(match_score, 100)
        
        save_kwargs = {
            'applicant': user,
            'match_score': match_score,
            'shared_skills': ", ".join(sorted(list(all_matches)))
        }
        
        if resume:
            save_kwargs['resume'] = resume
            # Update profile skills if this is a fresh upload
            if not use_profile_resume and hasattr(user, 'profile'):
                try:
                    extracted_profile_skills = extract_skills(resume_text)
                    if extracted_profile_skills:
                        user.profile.skills = extracted_profile_skills
                        user.profile.save()
                except Exception as e:
                    print(f"Profile skill update failed: {e}")
            
        serializer.save(**save_kwargs)

    def perform_update(self, serializer):
        instance = serializer.save()
        self.send_status_notification(instance)

    def send_status_notification(self, application):
        """Mock function to simulate sending a notification/email"""
        applicant_email = application.applicant.email
        job_title = application.job.title
        new_status = application.status.upper()
        
        print(f"\n--- [MOCK NOTIFICATION] ---")
        print(f"To: {applicant_email}")
        print(f"Subject: Application Update - {job_title}")
        print(f"Body: Hello {application.applicant.username}, your application status for '{job_title}' has been updated to: {new_status}.")
        print(f"---------------------------\n")

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def protected_view(request):
    return Response({'message': 'This is a protected view!', 'user': request.user.username})

@api_view(['GET'])
def hello_world(request):
    return Response({'message': 'Hello from Django!'})

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def branding_view(request):
    """
    Publicly accessible endpoint to get Site Branding.
    Returns the branding of the first company in the system as a global default.
    """
    company = Company.objects.first()
    if company:
        return Response({
            'name': company.name,
            'logo': request.build_absolute_uri(company.logo.url) if company.logo else None
        })
    return Response({
        'name': 'Resume Screener',
        'logo': None
    })

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def seeker_stats_view(request):
    user = request.user
    total_jobs = JobPosting.objects.filter(status='open', is_active=True).count()
    applications = Application.objects.filter(applicant=user)
    
    stats = {
        'total_jobs': total_jobs,
        'applied': applications.count(),
        'shortlisted': applications.filter(status='shortlisted').count(),
        'rejected': applications.filter(status='rejected').count(),
        'interviews': applications.filter(status='interview').count(),
    }
    return Response(stats)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def seeker_recommendations_view(request):
    user = request.user
    try:
        profile = user.profile
        profile_skills_str = profile.skills or ""
    except UserProfile.DoesNotExist:
        profile_skills_str = ""

    user_skills_list = split_skills(profile_skills_str)
    
    jobs = JobPosting.objects.filter(status='open', is_active=True).order_by('-created_at')
    
    recommendations = []
    
    for job in jobs:
        # Fallback to requirements if required_skills is empty
        required_skills_str = job.required_skills or job.requirements or ""
        required_skills_list = split_skills(required_skills_str)
        
        req_set = set(required_skills_list)
        user_set = set(user_skills_list)
        
        match_score = 0
        missing_skills = req_set

        if req_set:
            matches = req_set.intersection(user_set)
            if matches:
                score_float = (len(matches) / len(req_set)) * 100
                match_score = int(round(score_float))
                missing_skills = req_set.difference(user_set)
        
        job_data = {
            'id': job.id,
            'title': job.title,
            'company_name': job.recruiter.username,
            'company_logo': None,
            'match_score': match_score,
            'required_skills': required_skills_str,
            'missing_skills': ", ".join(sorted(list(missing_skills))),
            'location': job.location,
            'job_type': job.job_type,
            'salary_range': job.salary_range
        }
            
        try:
            if job.company:
                job_data['company_name'] = job.company.name
                if job.company.logo:
                    job_data['company_logo'] = request.build_absolute_uri(job.company.logo.url)
        except Exception:
            pass
            
        recommendations.append(job_data)

    recommendations = sorted(recommendations, key=lambda x: x['match_score'], reverse=True)[:5]
    
    return Response(recommendations)

class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['POST'])
    def mark_all_as_read(self, request):
        self.get_queryset().update(is_read=True)
        return Response({'status': 'notifications marked as read'})
