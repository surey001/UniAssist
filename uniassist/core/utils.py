from .models import *

def study_analysis(user):
    logs = StudyLog.objects.filter(user=user)

    if not logs.exists():
        return {
            "avg": 0,
            "trend": "stable",
            "message": "No study data available"
        }

    hours = [log.hours for log in logs]
    avg = sum(hours) / len(hours)

    # simple trend
    if len(hours) >= 2:
        if hours[-1] > hours[0]:
            trend = "improving"
        elif hours[-1] < hours[0]:
            trend = "declining"
        else:
            trend = "stable"
    else:
        trend = "stable"

    return {
        "avg": round(avg, 2),
        "trend": trend,
        "message": "Keep tracking your study pattern"
    }


def attendance_risk(user):
    records = Attendance.objects.filter(user=user)
    result = []

    for r in records:
        if r.total == 0:
            continue

        percent = (r.attended / r.total) * 100

        # ✅ Correct status logic
        if percent < 75:
            status = "Danger"
        elif percent < 85:
            status = "Warning"
        else:
            status = "Safe"

        # ✅ Correct calculation
        needed = 0
        if percent < 75:
            needed = int((0.75 * r.total - r.attended) / (1 - 0.75))

        result.append({
            "subject": r.subject.name,
            "percent": round(percent, 1),
            "needed": needed,
            "status": status
        })

    return result

def habit_analysis(user):
    habits = Habit.objects.filter(user=user)

    if not habits.exists():
        return {
            "rate": 0,
            "message": "No habit data available"
        }

    completed = sum(1 for h in habits if h.completed)
    total = habits.count()

    rate = (completed / total) * 100

    return {
        "rate": round(rate, 1),
        "message": "Keep improving consistency"
    }


def resume_score(user):
    resume = Resume.objects.filter(user=user).last()
    if not resume:
        return 0

    content = resume.content.lower()

    keywords = ["project", "skill", "experience", "education", "internship"]
    score = sum(1 for k in keywords if k in content)

    return score * 20

import re

def analyze_resume(content):
    text = content.lower()

    score = 0
    feedback = []

    # =========================
    # SECTION CHECK
    # =========================

    sections = {
        "education": 15,
        "skills": 20,
        "project": 20,
        "experience": 20,
        "certification": 10
    }

    for sec, value in sections.items():
        if sec in text:
            score += value
        else:
            feedback.append(f"Add {sec} section")

    # =========================
    # KEYWORD CHECK (TECH)
    # =========================

    keywords = [
        "python", "java", "c++", "machine learning",
        "data science", "django", "sql", "html", "css",
        "javascript", "react", "api"
    ]

    keyword_count = sum(1 for k in keywords if k in text)

    if keyword_count >= 6:
        score += 20
    elif keyword_count >= 3:
        score += 10
        feedback.append("Add more technical skills")
    else:
        feedback.append("Include relevant technical keywords")

    # =========================
    # PROJECT QUALITY CHECK
    # =========================

    if "project" in text:
        if len(re.findall(r"project", text)) >= 2:
            score += 10
        else:
            feedback.append("Add more projects with details")

    # =========================
    # LENGTH CHECK
    # =========================

    word_count = len(text.split())

    if word_count < 150:
        feedback.append("Resume is too short")
    elif word_count > 800:
        feedback.append("Resume is too long")
    else:
        score += 5

    # =========================
    # FINAL NORMALIZATION
    # =========================

    score = min(score, 100)

    # =========================
    # STRENGTH LEVEL
    # =========================

    if score < 40:
        level = "🚨 Weak Resume"
    elif score < 70:
        level = "⚠️ Average Resume"
    else:
        level = "🔥 Strong Resume"

    return score, feedback, level


def feedback_analysis(user):
    feedbacks = Feedback.objects.filter(user=user)

    if not feedbacks:
        return 0

    avg = sum(f.rating for f in feedbacks) / feedbacks.count()
    return round(avg, 2)


def behavioral_analysis(user):
    study = study_analysis(user)
    habit = habit_analysis(user)
    attendance = attendance_risk(user)

    risk_count = sum(1 for a in attendance if a["percent"] < 75)

    if "Low" in study and "Drift" in habit and risk_count > 0:
        return "🚨 HIGH RISK"
    elif risk_count > 0:
        return "⚠️ MEDIUM RISK"
    else:
        return "✅ SAFE"
    
