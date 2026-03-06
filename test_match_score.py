import re
from api.utils.resume_processor import match_skills_in_text

def split_skills(s):
    return [skill.strip().lower() for skill in re.split(r'[,/\n]', s) if skill.strip()]

def calculate_match(resume_text, required_skills_str, profile_skills_str=""):
    required_skills_list = split_skills(required_skills_str)
    profile_skills_list = split_skills(profile_skills_str)
    
    matches_in_text = match_skills_in_text(resume_text, required_skills_list)
    matches_in_text_list = split_skills(matches_in_text)
    
    all_matches = set(matches_in_text_list)
    for skill in required_skills_list:
        if skill in profile_skills_list:
            all_matches.add(skill)
            
    score = 0
    if required_skills_list:
        score = (len(all_matches) / len(required_skills_list)) * 100
        
    return score, sorted(list(all_matches))

# Test Case 1: Complex skills (C++, .NET)
resume_1 = "I am a C++ developer working with .NET and React."
req_1 = "C++, .NET, Python"
score_1, matches_1 = calculate_match(resume_1, req_1)
print(f"Test 1 - Score: {score_1:.1f}%, Matches: {matches_1}")

# Test Case 2: Slashes and Spaces
resume_2 = "Experience in HTML/CSS and Tailwind CSS."
req_2 = "HTML, CSS, Tailwind CSS"
score_2, matches_2 = calculate_match(resume_2, req_2)
print(f"Test 2 - Score: {score_2:.1f}%, Matches: {matches_2}")

# Test Case 3: Profile Fallback
resume_3 = "Just a resume without keywords."
req_3 = "Python, Django"
prof_3 = "Python, Django, AWS"
score_3, matches_3 = calculate_match(resume_3, req_3, prof_3)
print(f"Test 3 - Score: {score_3:.1f}%, Matches: {matches_3}")
