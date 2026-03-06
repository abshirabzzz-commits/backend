from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import UserProfile, Application
from collections import Counter

def format_skill_name(skill):
    skill = skill.lower()
    acronyms = {'html': 'HTML', 'css': 'CSS', 'api': 'API', 'ui': 'UI', 'ux': 'UX', 'aws': 'AWS', 'sql': 'SQL', 'php': 'PHP'}
    if skill in acronyms:
        return acronyms[skill]
    
    special_cases = {
        'node.js': 'Node.js', 
        'react.js': 'React.js', 
        'vue.js': 'Vue.js', 
        'next.js': 'Next.js', 
        'javascript': 'JavaScript', 
        'typescript': 'TypeScript'
    }
    if skill in special_cases:
        return special_cases[skill]
        
    return skill.title()

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def global_skill_distribution(request):
    """
    Returns the frequency of each skill across candidates who have applied to this HR's jobs.
    Only accessible by HR users.
    """
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'hr':
        return Response({"error": "Only HR users can access global skill analytics."}, status=403)

    # Get all skills from applicants who applied to this recruiter's jobs
    profiles = Application.objects.filter(job__recruiter=request.user).values_list('applicant__profile__skills', flat=True)
    
    all_skills = []
    for skill_str in profiles:
        if skill_str:
            # Split by comma, strip whitespace, and normalize to lowercase
            skills = [s.strip().lower() for s in skill_str.split(',') if s.strip()]
            all_skills.extend(skills)
    
    # Count occurrences
    skill_counts = Counter(all_skills)
    
    # Format for chart (name, value) sorted by frequency
    chart_data = [
        {"name": format_skill_name(skill), "value": count}
        for skill, count in skill_counts.most_common(10) # Top 10 skills
    ]
    
    return Response(chart_data)
