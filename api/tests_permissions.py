from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import JobPosting

class JobPermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='hr', password='password123')
        JobPosting.objects.create(
            recruiter=self.user,
            title='Test Job',
            description='Test Desc',
            is_active=True
        )

    def test_get_jobs_unauthenticated(self):
        """Test that anyone can list jobs."""
        response = self.client.get('/api/jobs/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_post_job_unauthenticated(self):
        """Test that unauthenticated users cannot create jobs."""
        response = self.client.post('/api/jobs/', {'title': 'Hack'})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
