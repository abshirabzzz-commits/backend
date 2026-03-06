import re
import io
from pypdf import PdfReader
import docx

# A predefined list of common tech skills. 
# In a production environment, this could be a larger database or an NLP model.
COMMON_SKILLS = [
    'python', 'django', 'javascript', 'react', 'node.js', 'typescript', 'next.js',
    'html', 'css', 'tailwind', 'bootstrap', 'sql', 'postgresql', 'mongodb', 'aws',
    'docker', 'kubernetes', 'git', 'github', 'agile', 'scrum', 'project management',
    'machine learning', 'data analysis', 'pandas', 'numpy', 'scikit-learn', 'tensorflow',
    'pytorch', 'fastapi', 'flask', 'rest api', 'graphql', 'java', 'spring boot',
    'cpp', 'c#', 'rust', 'go', 'php', 'laravel', 'mysql', 'redis', 'elasticsearch'
]

SKILL_NORMALIZATION_MAP = {
    'reactjs': 'react',
    'react.js': 'react',
    'react js': 'react',
    'nodejs': 'node',
    'node.js': 'node',
    'node js': 'node',
    'nextjs': 'next.js',
    'next js': 'next.js',
    'vuejs': 'vue',
    'vue.js': 'vue',
    'golang': 'go',
    'postgresql': 'postgres',
    'mongodb': 'mongo',
}

def split_skills(skills_str):
    if not skills_str:
        return []
    
    # Remove brackets and quotes commonly sent via list-like string arrays
    clean_str = str(skills_str).translate(str.maketrans('', '', "[]\"'"))
    
    # Split by comma, slash, or newline
    raw_skills = [s.strip().lower() for s in re.split(r'[,/\n]', clean_str) if s.strip()]
    
    # Normalize skills
    normalized_skills = []
    for s in raw_skills:
        # Use the map if available, otherwise keep original
        normalized_skills.append(SKILL_NORMALIZATION_MAP.get(s, s))
        
    return normalized_skills

def extract_text_from_pdf(file):
    try:
        reader = PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + " "
        return text
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return ""

def extract_text_from_docx(file):
    try:
        doc = docx.Document(file)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    except Exception as e:
        print(f"Error extracting DOCX: {e}")
        return ""

def extract_skills(text):
    """
    Auto-extracts skills from raw text using a predefined COMMON_SKILLS list.
    Used for profile auto-population.
    """
    if not text:
        return ""
    
    return match_skills_in_text(text, COMMON_SKILLS)

# Pre-calculate inverse map: normalized_skill -> [aliases]
INVERSE_NORMALIZATION_MAP = {}
for alias, norm in SKILL_NORMALIZATION_MAP.items():
    if norm not in INVERSE_NORMALIZATION_MAP:
        INVERSE_NORMALIZATION_MAP[norm] = []
    INVERSE_NORMALIZATION_MAP[norm].append(alias)

def match_skills_in_text(text, target_skills):
    """
    Finds matches for a specific list of target_skills in the given text,
    including their known aliases/synonyms.
    Returns a comma-separated string of found skills.
    """
    if not text or not target_skills:
        return ""
    
    text = text.lower()
    found_skills = []
    
    # target_skills is assumed to be a list of NORMALIZED skill names
    for skill in target_skills:
        skill = skill.strip().lower()
        if not skill:
            continue
            
        # Also check for aliases if any
        search_terms = {skill}
        search_terms.update(INVERSE_NORMALIZATION_MAP.get(skill, []))
        
        match_found = False
        for term in search_terms:
            # Use lookarounds to match as "whole words"
            escaped_term = re.escape(term)
            pattern = r'(?<!\w)' + escaped_term + r'(?!\w)'
            
            if re.search(pattern, text):
                match_found = True
                break
        
        if match_found:
            found_skills.append(skill)
            
    # Remove duplicates and join
    return ", ".join(sorted(list(set(found_skills))))

def extract_text_from_resume(resume_file):
    """
    Extracts raw text from a resume file (PDF, DOCX, or Text).
    """
    filename = resume_file.name.lower()
    text = ""
    
    # Reset file pointer
    resume_file.seek(0)
    
    try:
        if filename.endswith('.pdf'):
            text = extract_text_from_pdf(resume_file)
        elif filename.endswith('.docx'):
            text = extract_text_from_docx(resume_file)
        else:
            # Fallback for plain text or others
            text = resume_file.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(f"Error reading resume file {filename}: {e}")
            
    return text

def process_resume(resume_file):
    """
    Legacy wrapper for profile auto-extraction.
    """
    text = extract_text_from_resume(resume_file)
    return extract_skills(text)
