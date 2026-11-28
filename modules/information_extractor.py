import re


def extract_email(text):
    if not text:
        return None
    pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
    match = re.search(pattern, text)
    return match.group() if match else None


def extract_phone(text):
    if not text:
        return None
    pattern = r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)'
    match = re.search(pattern, text)
    return match.group() if match else None


def extract_linkedin(text):
    if not text:
        return None
    pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/[\w-]+/?'
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group().rstrip("/") if match else None


def extract_github(text):
    if not text:
        return None
    pattern = r'(?:https?://)?(?:www\.)?github\.com/[\w-]+/?'
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group().rstrip("/") if match else None


def extract_personal_information(text):
    return {
        "email": extract_email(text),
        "phone": extract_phone(text),
        "linkedin": extract_linkedin(text),
        "github": extract_github(text),
    }


TECHNICAL_SKILLS = [
    "Python",
    "Java",
    "C",
    "C++",
    "JavaScript",
    "HTML",
    "CSS",
    "PHP",
    "SQL",
    "MySQL",
    "PostgreSQL",
    "MongoDB",
    "React",
    "Node.js",
    "Django",
    "Flask",
    "Streamlit",
    "Machine Learning",
    "Data Science",
    "Power BI",
    "Tableau",
    "Excel",
    "Git",
    "GitHub",
    "Linux",
    "AWS",
    "Azure",
    "Figma"
]

SOFT_SKILLS = [
    "Communication",
    "Leadership",
    "Teamwork",
    "Problem Solving",
    "Time Management",
    "Critical Thinking",
    "Creativity",
    "Adaptability",
    "Decision Making",
    "Public Speaking",
    "Collaboration"
]

def extract_skills(text):

    technical_found = []
    soft_found = []

    for skill in TECHNICAL_SKILLS:

        pattern = r'(?<!\w)' + re.escape(skill) + r'(?!\w)'

        if re.search(pattern, text, re.IGNORECASE):
            technical_found.append(skill)

    for skill in SOFT_SKILLS:

        pattern = r'(?<!\w)' + re.escape(skill) + r'(?!\w)'

        if re.search(pattern, text, re.IGNORECASE):
            soft_found.append(skill)

    return {
        "technical_skills": technical_found,
        "soft_skills": soft_found
    }


def extract_education(text):

    lines = text.split("\n")

    education_details = []

    education_keywords = [
        "education",
        "academic background",
        "qualifications",
        "educational qualifications"
    ]

    degree_keywords = [
        "bachelor",
        "master",
        "b.sc",
        "bcom",
        "b.a",
        "b.tech",
        "m.sc",
        "mca",
        "mba",
        "phd",
        "hsc",
        "ssc",
        "diploma"
    ]

    inside_education = False

    for line in lines:

        line = line.strip()

        if not line:
            continue

        if any(keyword in line.lower() for keyword in education_keywords):
            inside_education = True
            continue

        if inside_education:

            if any(keyword in line.lower() for keyword in degree_keywords):

                education_details.append(line)

    return education_details


def extract_projects_and_experience(text):

    lines = text.split("\n")

    projects = []
    experience = []

    current_section = None

    project_headers = [
        "projects",
        "academic projects",
        "personal projects"
    ]

    experience_headers = [
        "experience",
        "work experience",
        "professional experience",
        "internship",
        "internships"
    ]

    for line in lines:

        line = line.strip()

        if not line:
            continue

        heading = line.lower().strip(": ")

        if heading in project_headers:
            current_section = "projects"
            continue

        elif heading in experience_headers:
            current_section = "experience"
            continue

        elif heading in ["education", "skills", "certifications",
                         "achievements", "technical skills",
                         "soft skills"]:
            current_section = None
            continue

        if current_section == "projects":
            projects.append(line)

        elif current_section == "experience":
            experience.append(line)

    return {
        "projects": projects,
        "experience": experience
    }


def extract_certifications_and_achievements(text):

    lines = text.split("\n")

    certifications = []
    achievements = []

    current_section = None

    certification_headers = [
        "certifications",
        "certificates",
        "licenses",
        "courses",
        "training"
    ]

    achievement_headers = [
        "achievements",
        "accomplishments",
        "awards",
        "honors",
        "honours"
    ]

    other_headers = [
        "education",
        "skills",
        "technical skills",
        "soft skills",
        "projects",
        "experience",
        "work experience",
        "professional experience",
        "internships"
    ]

    for line in lines:

        line = line.strip()

        if not line:
            continue

        heading = line.lower().strip(": ")

        if heading in certification_headers:
            current_section = "certifications"
            continue

        elif heading in achievement_headers:
            current_section = "achievements"
            continue

        elif heading in other_headers:
            current_section = None
            continue

        if current_section == "certifications":
            certifications.append(line)

        elif current_section == "achievements":
            achievements.append(line)

    return {
        "certifications": certifications,
        "achievements": achievements
    }