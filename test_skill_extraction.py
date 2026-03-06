from api.utils.resume_processor import extract_skills

test_text = """
I am a Python developer with experience in Django, React, and AWS.
I also know Javascript and have worked with Docker and Kubernetes.
Recently I started learning Machine Learning with Pandas and Numpy.
"""

skills = extract_skills(test_text)
print(f"Extracted Skills: {skills}")

expected = ['python', 'django', 'react', 'aws', 'javascript', 'docker', 'kubernetes', 'machine learning', 'pandas', 'numpy']
found = [s.strip() for s in skills.split(',')]

for exp in expected:
    if exp in found:
        print(f"Found: {exp} [PASS]")
    else:
        print(f"Found: {exp} [FAIL]")
