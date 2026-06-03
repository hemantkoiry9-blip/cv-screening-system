import re
import string
from collections import Counter

# Try to import optional libraries
try:
    import PyPDF2
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    from docx import Document
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False


# ── Text extraction ──────────────────────────────────────────────────────────

def extract_text_from_pdf(filepath):
    if not PDF_SUPPORT:
        return f"[PDF parsing unavailable – install PyPDF2]  File: {filepath}"
    try:
        text = []
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text.append(page.extract_text() or '')
        return '\n'.join(text)
    except Exception as e:
        return f"Error reading PDF: {e}"


def extract_text_from_docx(filepath):
    if not DOCX_SUPPORT:
        return f"[DOCX parsing unavailable – install python-docx]  File: {filepath}"
    try:
        doc = Document(filepath)
        return '\n'.join(p.text for p in doc.paragraphs)
    except Exception as e:
        return f"Error reading DOCX: {e}"


# ── Helpers ──────────────────────────────────────────────────────────────────

STOPWORDS = {
    'a','an','the','and','or','but','in','on','at','to','for','of','with',
    'by','from','up','about','into','through','during','is','are','was',
    'were','be','been','being','have','has','had','do','does','did','will',
    'would','could','should','may','might','shall','can','need','dare',
    'ought','used','able','i','we','you','he','she','it','they','them',
    'their','this','that','these','those','what','which','who','whom',
    'when','where','why','how','all','each','every','both','few','more',
    'most','other','some','such','no','not','only','same','so','than',
    'too','very','just','because','as','until','while','although','though',
    'since','unless','whether','if','then','else','also','well','its',
    'our','your','my','his','her','its','their'
}

TECH_SKILLS = [
    # Languages
    'python','java','javascript','typescript','c++','c#','ruby','go','rust',
    'swift','kotlin','php','scala','r','matlab','perl','bash','shell',
    # Web
    'html','css','react','angular','vue','nodejs','django','flask','fastapi',
    'spring','express','nextjs','nuxtjs','svelte','jquery','bootstrap',
    'tailwind','graphql','rest','restful','api',
    # Data / ML
    'machine learning','deep learning','nlp','computer vision','tensorflow',
    'pytorch','keras','scikit-learn','pandas','numpy','matplotlib','seaborn',
    'data science','data analysis','big data','spark','hadoop',
    # Databases
    'mysql','postgresql','mongodb','sqlite','redis','elasticsearch','oracle',
    'sql','nosql','dynamodb','firebase','cassandra',
    # Cloud / DevOps
    'aws','azure','gcp','docker','kubernetes','ci/cd','jenkins','github actions',
    'terraform','ansible','linux','git','devops','microservices',
    # Other
    'agile','scrum','jira','unit testing','selenium','excel','tableau','power bi',
]


def tokenize(text):
    text = text.lower()
    text = re.sub(r'[^\w\s\+\#]', ' ', text)
    return [w for w in text.split() if w not in STOPWORDS and len(w) > 1]


def extract_ngrams(text, n=2):
    tokens = tokenize(text)
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens)-n+1)]


def extract_skills_from_text(text):
    text_lower = text.lower()
    found = []
    for skill in TECH_SKILLS:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


def extract_name(text):
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:5]:
        words = line.split()
        if 2 <= len(words) <= 4 and all(w[0].isupper() for w in words if w.isalpha()):
            if not any(kw in line.lower() for kw in ['resume','cv','curriculum','vitae','phone','email','address']):
                return line
    return 'Unknown'


def extract_email(text):
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    return match.group(0) if match else ''


# ── Scoring ──────────────────────────────────────────────────────────────────

def compute_keyword_score(resume_tokens, job_tokens):
    resume_set = set(resume_tokens)
    job_set = set(job_tokens)
    if not job_set:
        return 0.0
    overlap = resume_set & job_set
    return len(overlap) / len(job_set)


def compute_skill_score(resume_skills, required_skills, job_skills):
    required = set(s.strip().lower() for s in required_skills.split(',') if s.strip())
    preferred = set(s.strip().lower() for s in job_skills.split(',') if s.strip())
    resume_set = set(resume_skills)

    req_matched = required & resume_set
    pref_matched = preferred & resume_set

    req_score = (len(req_matched) / len(required)) if required else 0
    pref_score = (len(pref_matched) / len(preferred)) if preferred else 0

    return req_score * 0.7 + pref_score * 0.3, list(req_matched | pref_matched)


def compute_experience_score(resume_text):
    years_pattern = r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)'
    matches = re.findall(years_pattern, resume_text.lower())
    if matches:
        max_years = max(int(y) for y in matches)
        return min(max_years / 10, 1.0)
    return 0.3  # neutral when not detected


def get_recommendation(score):
    if score >= 80:
        return {'label': 'Strong Match', 'color': 'green', 'icon': '✅'}
    elif score >= 60:
        return {'label': 'Good Match', 'color': 'blue', 'icon': '👍'}
    elif score >= 40:
        return {'label': 'Partial Match', 'color': 'yellow', 'icon': '⚠️'}
    else:
        return {'label': 'Weak Match', 'color': 'red', 'icon': '❌'}


def generate_summary(name, score, matched, missing, recommendation):
    matched_str = ', '.join(matched[:5]) if matched else 'none detected'
    missing_str = ', '.join(missing[:5]) if missing else 'none'
    return (
        f"{name} scored {score:.0f}% – {recommendation['label']}. "
        f"Matched skills: {matched_str}. "
        f"Missing skills: {missing_str}."
    )


# ── Main entry point ─────────────────────────────────────────────────────────

def screen_resume(resume_text, job_text, requirements='', skills=''):
    resume_tokens = tokenize(resume_text)
    job_tokens = tokenize(job_text)

    # Keyword overlap
    kw_score = compute_keyword_score(resume_tokens, job_tokens)

    # Skill matching
    resume_skills = extract_skills_from_text(resume_text)
    skill_score, matched_skills = compute_skill_score(resume_skills, requirements, skills)

    # Experience
    exp_score = compute_experience_score(resume_text)

    # Final weighted score
    raw_score = (kw_score * 0.35 + skill_score * 0.50 + exp_score * 0.15) * 100
    final_score = min(round(raw_score, 1), 100.0)

    # Required skill set (for missing calculation)
    all_required = set()
    for s in (requirements + ',' + skills).split(','):
        s = s.strip().lower()
        if s:
            all_required.add(s)
    missing_skills = sorted(all_required - set(matched_skills))

    name = extract_name(resume_text)
    email = extract_email(resume_text)
    recommendation = get_recommendation(final_score)
    summary = generate_summary(name, final_score, matched_skills, missing_skills, recommendation)

    return {
        'name': name,
        'email': email,
        'score': final_score,
        'matched_skills': matched_skills,
        'missing_skills': missing_skills,
        'recommendation': recommendation,
        'summary': summary,
    }
