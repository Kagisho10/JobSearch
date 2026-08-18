import re

# canonical skill name -> regex fragments that indicate its presence.
# Word-ish fragments get \b boundaries; symbol-bearing ones (c++, .net, c#) don't need them.
SKILLS: dict[str, list[str]] = {
    # Languages
    "Python": [r"python"],
    "JavaScript": [r"javascript", r"\bjs\b"],
    "TypeScript": [r"typescript", r"\bts\b"],
    "Java": [r"\bjava\b"],
    "C#": [r"c#", r"c-sharp", r"csharp"],
    "C++": [r"c\+\+", r"\bcpp\b"],
    "C": [r"\bc\b(?!\+\+|#)"],
    "Go": [r"golang", r"\bgo\b"],
    "Rust": [r"\brust\b"],
    "PHP": [r"\bphp\b"],
    "Ruby": [r"\bruby\b"],
    "Swift": [r"\bswift\b"],
    "Kotlin": [r"\bkotlin\b"],
    "Scala": [r"\bscala\b"],
    "R": [r"\br\b"],
    "Dart": [r"\bdart\b"],
    "SQL": [r"\bsql\b"],
    "HTML": [r"html5?"],
    "CSS": [r"css3?"],
    # Frontend
    "React": [r"react\.?js", r"\breact\b"],
    "Vue.js": [r"vue\.?js", r"\bvue\b"],
    "Angular": [r"\bangular\b"],
    "Svelte": [r"\bsvelte\b"],
    "Next.js": [r"next\.?js"],
    "Redux": [r"\bredux\b"],
    "Tailwind CSS": [r"tailwind"],
    "Bootstrap": [r"\bbootstrap\b"],
    "Webpack": [r"\bwebpack\b"],
    # Backend / frameworks
    "Node.js": [r"node\.?js", r"\bnode\b"],
    "Express.js": [r"express\.?js"],
    "Django": [r"\bdjango\b"],
    "Flask": [r"\bflask\b"],
    "FastAPI": [r"fastapi"],
    "Spring Boot": [r"spring boot", r"\bspring\b"],
    "Laravel": [r"\blaravel\b"],
    "Ruby on Rails": [r"ruby on rails", r"\brails\b"],
    ".NET": [r"\.net", r"\bdotnet\b", r"asp\.net"],
    "GraphQL": [r"graphql"],
    "REST APIs": [r"rest api", r"restful", r"\brest\b"],
    "Microservices": [r"microservices?"],
    # Data
    "PostgreSQL": [r"postgres(?:ql)?"],
    "MySQL": [r"\bmysql\b"],
    "MongoDB": [r"mongodb", r"\bmongo\b"],
    "Redis": [r"\bredis\b"],
    "SQLite": [r"sqlite"],
    "Oracle DB": [r"oracle db", r"oracle database"],
    "Microsoft SQL Server": [r"sql server", r"\bmssql\b"],
    "Elasticsearch": [r"elasticsearch"],
    "Kafka": [r"\bkafka\b"],
    "RabbitMQ": [r"rabbitmq"],
    # Cloud / DevOps
    "AWS": [r"\baws\b", r"amazon web services"],
    "Azure": [r"\bazure\b"],
    "Google Cloud": [r"\bgcp\b", r"google cloud"],
    "Docker": [r"\bdocker\b"],
    "Kubernetes": [r"kubernetes", r"\bk8s\b"],
    "Terraform": [r"terraform"],
    "CI/CD": [r"ci/cd", r"ci-cd", r"continuous integration"],
    "Jenkins": [r"jenkins"],
    "GitHub Actions": [r"github actions"],
    "Git": [r"\bgit\b"],
    "Linux": [r"\blinux\b"],
    "Bash": [r"\bbash\b", r"shell script"],
    "Firebase": [r"firebase"],
    # Data science / ML
    "Machine Learning": [r"machine learning", r"\bml\b"],
    "Deep Learning": [r"deep learning"],
    "TensorFlow": [r"tensorflow"],
    "PyTorch": [r"pytorch"],
    "Pandas": [r"\bpandas\b"],
    "NumPy": [r"numpy"],
    "Data Analysis": [r"data analysis"],
    "Tableau": [r"tableau"],
    "Power BI": [r"power bi"],
    "Excel": [r"\bexcel\b"],
    # Mobile
    "Android": [r"\bandroid\b"],
    "iOS": [r"\bios\b"],
    "Flutter": [r"flutter"],
    "React Native": [r"react native"],
    "Unity": [r"unity3d", r"\bunity\b"],
    # Testing / tools / process
    "Selenium": [r"selenium"],
    "Unit Testing": [r"unit testing", r"unit tests"],
    "Jest": [r"\bjest\b"],
    "Pytest": [r"pytest"],
    "Cypress": [r"cypress"],
    "Jira": [r"\bjira\b"],
    "Figma": [r"figma"],
    "Agile": [r"\bagile\b"],
    "Scrum": [r"\bscrum\b"],
    "Salesforce": [r"salesforce"],
    "SAP": [r"\bsap\b"],
}

_COMPILED = {name: re.compile("|".join(patterns), re.IGNORECASE) for name, patterns in SKILLS.items()}


def extract_skills(text: str) -> set[str]:
    if not text:
        return set()
    return {name for name, pattern in _COMPILED.items() if pattern.search(text)}


def compare_skills(cv_text: str, job_text: str) -> dict:
    cv_skills = extract_skills(cv_text)
    job_skills = extract_skills(job_text)
    matched = sorted(cv_skills & job_skills)
    missing = sorted(job_skills - cv_skills)
    match_pct = round(100 * len(matched) / len(job_skills)) if job_skills else None
    return {
        "matched": matched,
        "missing": missing,
        "job_skills": sorted(job_skills),
        "cv_skills": sorted(cv_skills),
        "match_pct": match_pct,
    }
