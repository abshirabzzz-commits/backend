from django.contrib.auth.models import User
from rest_framework import serializers
from .models import UserProfile, Company, JobPosting, Application, Notification

class UserSerializer(serializers.ModelSerializer):
    role = serializers.CharField(write_only=True, required=False, default='job_seeker')

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'role')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        role = validated_data.pop('role', 'job_seeker')
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user, role=role)
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    company_name = serializers.CharField(source='user.profile.company.name', required=False, allow_blank=True)
    company_website = serializers.URLField(source='user.profile.company.website', required=False, allow_blank=True)
    company_location = serializers.CharField(source='user.profile.company.location', required=False, allow_blank=True)
    company_logo = serializers.ImageField(source='user.profile.company.logo', required=False, allow_null=True)

    class Meta:
        model = UserProfile
        fields = (
            'role', 'username', 'email', 'skills', 'full_name', 'resume', 
            'avatar', 'phone', 'designation', 'company_name', 
            'company_website', 'company_location', 'company_logo',
            'about', 'education', 'experience'
        )

class CompanySerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Company
        fields = '__all__'

class JobPostingSerializer(serializers.ModelSerializer):
    recruiter_name = serializers.ReadOnlyField(source='recruiter.username')
    company_name = serializers.SerializerMethodField()
    company_logo = serializers.SerializerMethodField()

    class Meta:
        model = JobPosting
        fields = '__all__'
        read_only_fields = ('recruiter', 'created_at')

    def get_company_name(self, obj):
        try:
            return obj.company.name
        except:
            return obj.recruiter.username

    def get_company_logo(self, obj):
        try:
            if obj.company and obj.company.logo:
                request = self.context.get('request')
                if request:
                    return request.build_absolute_uri(obj.company.logo.url)
                return obj.company.logo.url
        except:
            pass
        return None

class ApplicationSerializer(serializers.ModelSerializer):
    candidate_name = serializers.SerializerMethodField()
    applicant_name = serializers.SerializerMethodField()
    applicant_skills = serializers.ReadOnlyField(source='applicant.profile.skills')
    job_title = serializers.ReadOnlyField(source='job.title')
    job_required_skills = serializers.ReadOnlyField(source='job.required_skills')
    company_name = serializers.SerializerMethodField()
    company_logo = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ('applicant', 'applied_at', 'match_score', 'shared_skills')

    def get_candidate_name(self, obj):
        return self.get_applicant_name(obj)

    def get_applicant_name(self, obj):
        if hasattr(obj.applicant, 'profile') and obj.applicant.profile.full_name:
            return obj.applicant.profile.full_name
        return obj.applicant.username

    def get_company_name(self, obj):
        try:
            if obj.job.company:
                return obj.job.company.name
            return obj.job.recruiter.username
        except:
            return obj.job.recruiter.username

    def get_company_logo(self, obj):
        try:
            if obj.job.company and obj.job.company.logo:
                request = self.context.get('request')
                if request:
                    return request.build_absolute_uri(obj.job.company.logo.url)
                return obj.job.company.logo.url
        except:
            pass
        return None

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
        read_only_fields = ('user', 'created_at')
