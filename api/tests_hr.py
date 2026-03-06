from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import UserProfile, Company, JobPosting

class HRTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        # Create Job Seeker
        self.seeker_data = {
            'username': 'seeker',
            'email': 'seeker@test.com',
            'password': 'password123',
            'role': 'job_seeker'
        }
        # Create HR
        self.hr_data = {
            'username': 'recruiter',
            'email': 'hr@test.com',
            'password': 'password123',
            'role': 'hr'
        }

    def test_registration(self):
        # Register Job Seeker
        response = self.client.post('/api/register/', self.seeker_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='seeker').exists())
        self.assertEqual(User.objects.get(username='seeker').profile.role, 'job_seeker')

        # Register HR
        response = self.client.post('/api/register/', self.hr_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.get(username='recruiter').profile.role, 'hr')

    def test_company_profile_access(self):
        # Register and Login as HR
        self.client.post('/api/register/', self.hr_data)
        
        # Get Token
        response = self.client.post('/api/token/', {
            'username': 'recruiter',
            'password': 'password123'
        })
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + token)

        # Create Company Profile
        company_data = {
            'name': 'Tech Corp',
            'industry': 'Software',
            'description': 'Best tech company',
            'website': 'https://techcorp.com'
        }
        response = self.client.post('/api/company/', company_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Company.objects.count(), 1)
        # Verify it's linked to the recruiter
        recruiter_profile = UserProfile.objects.get(user__username='recruiter')
        self.assertEqual(Company.objects.get().id, recruiter_profile.company.id)

    def test_job_posting_access(self):
        # Register and Login as HR
        self.client.post('/api/register/', self.hr_data)
        
        # Get Token
        response = self.client.post('/api/token/', {
            'username': 'recruiter',
            'password': 'password123'
        })
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + token)

        # Create Job
        job_data = {
            'title': 'Developer',
            'description': 'Write code',
            'requirements': 'Know Python',
            'location': 'Remote',
            'salary_range': '100k',
            'is_active': True
        }
        response = self.client.post('/api/jobs/', job_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(JobPosting.objects.count(), 1)
        self.assertEqual(JobPosting.objects.get().recruiter.username, 'recruiter')
