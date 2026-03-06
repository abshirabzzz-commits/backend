from django.urls import path, include
from .views import (
    RegisterView, user_detail_view, CompanyViewSet, 
    JobPostingViewSet, ApplicationViewSet, NotificationViewSet,
    seeker_stats_view, seeker_recommendations_view,
    protected_view, hello_world, branding_view
)
from .analytics import global_skill_distribution
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework.routers import DefaultRouter

from django.views.decorators.csrf import csrf_exempt

router = DefaultRouter()
router.register(r'company', CompanyViewSet, basename='company')
router.register(r'jobs', JobPostingViewSet, basename='jobs')
router.register(r'applications', ApplicationViewSet, basename='applications')
router.register(r'notifications', NotificationViewSet, basename='notifications')

urlpatterns = [
    path('hello/', hello_world, name='hello_world'),
    path('branding/', branding_view, name='branding'),
    path('protected/', protected_view, name='protected_view'),
    path('register/', csrf_exempt(RegisterView.as_view()), name='auth_register'),
    path('me/', user_detail_view, name='user_detail'),
    path('profile/', user_detail_view, name='user_profile'),
    path('token/', csrf_exempt(TokenObtainPairView.as_view()), name='token_obtain_pair'),
    path('token/refresh/', csrf_exempt(TokenRefreshView.as_view()), name='token_refresh'),
    path('seeker/stats/', seeker_stats_view, name='seeker_stats'),
    path('seeker/recommendations/', seeker_recommendations_view, name='seeker_recommendations'),
    path('analytics/skills/', global_skill_distribution, name='global_skill_distribution'),
    path('', include(router.urls)),
]
