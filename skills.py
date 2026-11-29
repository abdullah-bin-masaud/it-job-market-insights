"""Core matching logic: which skills a job asks for, which the resume shows, and a weighted ATS-style score.

Applicant tracking systems mostly rank resumes by keyword overlap with the posting, so this does the same thing
in a transparent way: must-have skills count double, "nice to have" skills count once.
"""
import re
from dataclasses import dataclass, field

# Canonical skill -> alternative spellings.
VOCAB: dict[str, list[str]] = {
    "Python": [], "Java": [], "JavaScript": ["js"], "TypeScript": ["ts"], "C++": ["cpp"], "C#": ["csharp"],
    "Go": ["golang"], "PHP": [], "Ruby": [], "Kotlin": [], "Swift": [], "SQL": ["t-sql", "pl/sql"],
    "HTML": ["html5"], "CSS": ["css3", "scss"], "Bash": ["shell scripting"],
    "React": ["react.js", "reactjs"], "Angular": [], "Vue": ["vue.js"], "Node.js": ["nodejs"], "Express": [],
    "Django": [], "Flask": [], "FastAPI": [], "Spring Boot": ["spring"], "Laravel": [], ".NET": ["asp.net", "dotnet"],
    "REST API": ["rest", "restful", "rest apis"], "GraphQL": [], "Microservices": [],
    "Machine Learning": ["ml"], "Deep Learning": [], "Computer Vision": [], "NLP": ["natural language processing"],
    "PyTorch": [], "TensorFlow": ["keras"], "Scikit-Learn": ["sklearn"], "Pandas": [], "NumPy": [], "OpenCV": [],
    "Power BI": ["powerbi"], "Tableau": [], "Excel": ["microsoft excel"], "Data Analysis": ["data analytics"],
    "MySQL": [], "PostgreSQL": ["postgres"], "MongoDB": [], "SQLite": [], "Redis": [],
    "AWS": ["amazon web services"], "Azure": [], "GCP": ["google cloud"], "Docker": [], "Kubernetes": ["k8s"],
    "CI/CD": ["github actions", "jenkins"], "Git": ["github", "gitlab"], "Linux": ["ubuntu"],
    "Selenium": [], "Pytest": [], "Postman": [], "Manual Testing": [], "Automation Testing": ["test automation"],
    "Networking": ["computer networks"], "TCP/IP": ["tcp"], "Cybersecurity": ["cyber security"],
    "Embedded Systems": ["embedded"], "IoT": ["internet of things"], "Raspberry Pi": [], "Arduino": [],
    "Agile": ["scrum"], "OOP": ["object oriented", "object-oriented"], "Data Structures": ["algorithms"],
}
_NICE = re.compile(r"nice to have|bonus|\bplus\b|preferred|desirable|good to have|advantage", re.I)
_YEARS = re.compile(r"(\d{1,2})\s*\+?\s*(?:[-–to]+\s*\d{1,2}\s*)?years?[^.\n]{0,25}?experience", re.I)


def _pattern(term: str) -> re.Pattern:
    alts = [term] + VOCAB.get(term, [])
    return re.compile("|".join(r"(?<![a-z0-9+#])" + re.escape(a.lower()) + r"(?![a-z0-9+#])" for a in alts))


_PATTERNS = {t: _pattern(t) for t in VOCAB}
# "Go" the language: "golang" anywhere, or a capitalised "Go" in a list of languages / next to a role word.
_GO = re.compile(r"(?i:\bgolang\b)|\bGo\b(?=\s*[,/]\s*[A-Z]|\s+(?:developer|engineer|language|programming|services))"
                 r"|(?<=[,/] )Go\b|(?<=[,/])Go\b")


def find_skills(text: str) -> list[str]:
    low = (text or "").lower()
    return [t for t, p in _PATTERNS.items() if (_GO.search(text or "") if t == "Go" else p.search(low))]


@dataclass
class Requirements:
    must: list[str] = field(default_factory=list)
    nice: list[str] = field(default_factory=list)
    years: int | None = None


def extract_requirements(job_text: str) -> Requirements:
    req = Requirements()
    for sentence in re.split(r"(?<=[.!?\n])\s+|\n", job_text or ""):
        bucket = req.nice if _NICE.search(sentence) else req.must
        for skill in find_skills(sentence):
            if skill not in req.must and skill not in req.nice:
                bucket.append(skill)
    years = [int(m.group(1)) for m in _YEARS.finditer(job_text or "")]
    req.years = min(years) if years else None
    return req


def match(job_text: str, resume_text: str) -> dict:
    req = extract_requirements(job_text)
    have = set(find_skills(resume_text))
    m_must = [s for s in req.must if s in have]
    m_nice = [s for s in req.nice if s in have]
    total = 2 * len(req.must) + len(req.nice)
    score = round(100 * (2 * len(m_must) + len(m_nice)) / total) if total else 0
    missing_must = [s for s in req.must if s not in have]
    tips = [f"Add '{s}' to your skills or a project bullet if you have used it." for s in missing_must[:5]]
    if req.years and req.years >= 3:
        tips.append(f"The job asks for {req.years}+ years; highlight projects and internships that show equivalent work.")
    if score < 50 and not tips:
        tips.append("Mirror the job's wording: use the same skill names the posting uses.")
    return {
        "score": score,
        "verdict": "strong" if score >= 75 else "good" if score >= 50 else "weak",
        "matched": m_must + m_nice,
        "missing_must": missing_must,
        "missing_nice": [s for s in req.nice if s not in have],
        "years_required": req.years,
        "tips": tips,
    }
