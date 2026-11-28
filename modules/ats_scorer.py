import re

def detect_resume_sections(resume_text):

    lines = resume_text.lower().split("\n")

    section_aliases = {
        "education": [
            "education",
            "academic background",
            "educational qualifications"
        ],
        "skills": [
            "skills",
            "technical skills",
            "core competencies",
            "key skills"
        ],
        "projects": [
            "projects",
            "academic projects",
            "personal projects"
        ],
        "experience": [
            "experience",
            "work experience",
            "professional experience",
            "internships"
        ],
        "certifications": [
            "certifications",
            "certificates",
            "licenses"
        ],
        "achievements": [
            "achievements",
            "awards",
            "accomplishments",
            "honors",
            "honours"
        ]
    }

    detected_sections = []

    for line in lines:

        heading = re.sub(r'[^a-z ]', '', line).strip()

        for section, aliases in section_aliases.items():

            if heading in aliases and section not in detected_sections:
                detected_sections.append(section)

    return detected_sections



def calculate_ats_score(
    personal_info,
    skills,
    education,
    project_experience,
    extra_details,
    resume_text
):

    score = 0
    breakdown = {}

    # 1. Contact Information - 10 marks
    contact_score = 0

    if personal_info.get("email"):
        contact_score += 4

    if personal_info.get("phone"):
        contact_score += 4

    if personal_info.get("linkedin"):
        contact_score += 1

    if personal_info.get("github"):
        contact_score += 1

    breakdown["Contact Information"] = contact_score

    # 2. Resume Sections - 20 marks
    detected_sections =  detect_resume_sections(resume_text)

    section_marks = {
        "education":5,
        "skills":5,
        "projects":5,
        "experience":4,
        "certifications":2
    }

    section_score = 0

    for section, marks in section_marks.items():
        if section in detected_sections:
            section_score += marks

    breakdown["Resume Sections"] = section_score

    # 3. Skills - 20 marks
    technical_count = len(skills.get("technical_skills", []))
    soft_count = len(skills.get("soft_skills", []))

    skill_score = min(15, technical_count * 5)
    skill_score += min(5, soft_count * 2.5)

    breakdown["Skills"] = skill_score

    # 4. Education - 15 marks
    education_score = 15 if education else 0

    breakdown["Education"] = education_score

    # 5. Projects and Experience - 20 marks
    project_count = len(project_experience.get("projects", []))
    experience_count = len(project_experience.get("experience", []))

    project_score = min(10, project_count * 2)
    experience_score = min(10, experience_count * 2)

    breakdown["Projects and Experience"] = (
        project_score + experience_score
    )

    # 6. Certifications and Achievements - 15 marks
    certification_count = len(extra_details.get("certifications", []))
    achievement_count = len(extra_details.get("achievements", []))

    certification_score = min(10, certification_count * 5)
    achievement_score = min(5, achievement_count * 2.5)

    breakdown["Certifications and Achievements"] = (
        certification_score + achievement_score
    )

    # Calculate total
    score = round(sum(breakdown.values()))

    # Generate suggestions
    suggestions = []

    if not personal_info.get("email"):
        suggestions.append("Add a valid email address.")

    if not personal_info.get("phone"):
        suggestions.append("Add your contact number.")

    if technical_count < 3:
        suggestions.append("Include more relevant technical skills.")

    if not education:
        suggestions.append("Add your educational qualifications.")

    if not project_count:
        suggestions.append("Include relevant academic or personal projects.")

    if not experience_count:
        suggestions.append("Add internship or work experience, if available.")

    if not certification_count:
        suggestions.append("Add relevant certifications, if available.")

    return {
        "ats_score": score,
        "score_breakdown": breakdown,
        "suggestions": suggestions
    }

def analyze_resume_length(resume_text, page_count):

    word_count = len(resume_text.split())

    if word_count < 100:
        length_status = "Too Short"
        suggestion = "Your resume has very little content. Add relevant details."

    elif word_count <= 800:
        length_status = "Good"
        suggestion = "Your resume has a reasonable amount of content."

    else:
        length_status = "Too Long"
        suggestion = "Consider removing unnecessary information."

    if page_count <= 2:
        page_status = "Good"
        page_suggestion = "Your resume has a suitable page count."
    else:
        page_status = "Long"
        page_suggestion = "Consider reducing your resume to 1–2 pages."

    return {
        "word_count": word_count,
        "page_count": page_count,
        "length_status": length_status,
        "page_status": page_status,
        "suggestions": [suggestion, page_suggestion]
    }

def check_text_readability(resume_text):

    if not resume_text or len(resume_text.strip()) == 0:
        return {
            "status": "Poor",
            "message": "No readable text found in the resume."
        }

    total_characters = len(resume_text)
    readable_characters = sum(
        char.isalnum() or char.isspace() or char in ".,:;!?@()-/"
        for char in resume_text
    )

    readability_percentage = (
        readable_characters / total_characters
    ) * 100

    if readability_percentage >= 85:
        status = "Good"
        message = "Resume text is readable."

    elif readability_percentage >= 65:
        status = "Average"
        message = "Some unusual characters were detected."

    else:
        status = "Poor"
        message = "Resume may contain difficult-to-read text."

    return {
        "status": status,
        "readability_percentage": round(readability_percentage, 2),
        "message": message
    }

def detect_unusual_symbols(resume_text):

    total_characters = len(resume_text)

    if total_characters == 0:
        return {
            "status": "Poor",
            "symbol_count": 0,
            "message": "No resume text available."
        }

    unusual_symbols = []

    for char in resume_text:
        if not char.isalnum() and not char.isspace():
            if char not in ".,:;!?@()/-_+%&'\"":
                unusual_symbols.append(char)

    symbol_count = len(unusual_symbols)

    symbol_percentage = (
        symbol_count / total_characters
    ) * 100

    if symbol_percentage <= 2:
        status = "Good"
        message = "Very few unusual symbols detected."

    elif symbol_percentage <= 5:
        status = "Average"
        message = "Some unusual symbols detected."

    else:
        status = "Needs Improvement"
        message = "Many unusual symbols detected. Review your resume formatting."

    return {
        "status": status,
        "symbol_count": symbol_count,
        "symbol_percentage": round(symbol_percentage, 2),
        "message": message
    }

def detect_missing_sections(resume_text):

    detected_sections = detect_resume_sections(resume_text)

    important_sections = {
        "education": "Add your educational qualifications.",
        "skills": "Add your technical and soft skills.",
        "projects": "Include academic or personal projects.",
        "experience": "Add internships or work experience, if available.",
        "certifications": "Include relevant certifications, if available.",
        "achievements": "Mention academic or extracurricular achievements, if available."
    }

    missing_sections = []

    for section, suggestion in important_sections.items():

        if section not in detected_sections:
            missing_sections.append({
                "section": section.title(),
                "suggestion": suggestion
            })

    return {
        "detected_sections": detected_sections,
        "missing_sections": missing_sections
    }

def analyze_content_quality(resume_text):

    lines = resume_text.split("\n")

    content_lines = []

    ignored_headings = [
        "education", "skills", "technical skills",
        "soft skills", "projects", "experience",
        "work experience", "certifications",
        "achievements", "contact"
    ]

    for line in lines:
        line = line.strip()

        if not line:
            continue

        if line.lower().strip(": ") in ignored_headings:
            continue

        if len(line.split()) >= 3:
            content_lines.append(line)

    total_lines = len(content_lines)

    if total_lines == 0:
        return {
            "status": "Poor",
            "message": "Not enough meaningful content was detected.",
            "suggestion": "Add detailed descriptions of your education, projects and experience."
        }

    short_lines = [
        line for line in content_lines
        if len(line.split()) < 5
    ]

    short_percentage = (len(short_lines) / total_lines) * 100

    if short_percentage <= 30:
        status = "Good"
        message = "Most content entries have reasonable descriptions."

    elif short_percentage <= 60:
        status = "Average"
        message = "Some content entries may need more detail."

    else:
        status = "Needs Improvement"
        message = "Many content entries are very short."

    return {
        "status": status,
        "total_content_lines": total_lines,
        "short_lines": short_lines,
        "message": message,
        "suggestion": "Use specific descriptions explaining what you did, which tools you used, and what results you achieved."
    }