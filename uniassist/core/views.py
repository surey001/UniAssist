from django.shortcuts import render, redirect
from .models import *
from .utils import *
import json
from django.contrib.auth.decorators import login_required

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from .ml_model import predict_risk, predict_study_trend
from django.contrib import messages

import random
from django.core.mail import send_mail
from .models import Profile, OTP
from django.utils import timezone
from datetime import timedelta


# =========================
# ROLE HELPERS
# =========================

def is_teacher(user):
    return hasattr(user, 'profile') and user.profile.role == 'teacher'


def is_student(user):
    return hasattr(user, 'profile') and user.profile.role == 'student'


# =========================
# AUTHENTICATION
# =========================

def register_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')   # ✅ NEW
        password = request.POST.get('password')
        role = request.POST.get('role')
        year = request.POST.get('year')
        semester = request.POST.get('semester')

        # 🔹 Validation
        if not username or not email or not password or not role:
            messages.error(request, "All fields are required")
            return render(request, 'core/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, 'core/register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return render(request, 'core/register.html')

        # 🔹 Create user (INACTIVE)
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            is_active=False   # 🚨 IMPORTANT
        )

        # 🔹 Profile
        profile = user.profile
        profile.role = role

        if role == "student":
            if not year or not semester:
                messages.error(request, "Year and Semester required")
                user.delete()
                return render(request, 'core/register.html')

            try:
                profile.year = int(year)
                profile.semester = int(semester)
            except:
                messages.error(request, "Invalid year/semester")
                user.delete()
                return render(request, 'core/register.html')
        else:
            profile.year = None
            profile.semester = None

        profile.save()

        # 🔹 Generate OTP
        otp = str(random.randint(100000, 999999))
        OTP.objects.create(user=user, otp=otp)

        # 🔹 DEBUG (VERY IMPORTANT)
        print("OTP is:", otp)

        # 🔹 Send Email
        try:
            send_mail(
                "UniAssist OTP Verification",
                f"Your OTP is {otp}",
                "surendhar0110@gmail.com",
                [email],
                fail_silently=False,
            )
        except Exception as e:
            print("Email Error:", e)
            messages.error(request, "Email sending failed (check console)")

        # 🔹 Store email in session
        request.session['email'] = email

        return redirect('verify_otp')

    return render(request, 'core/register.html')


def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(username=user_obj.username, password=password)

            if user is not None:
                if user.is_active:
                    login(request, user)

                    # 🔥 ROLE-BASED REDIRECT
                    role = user.profile.role

                    if role == "student":
                        return redirect("student_dashboard")
                    elif role == "teacher":
                        return redirect("teacher_dashboard")
                    elif role == "admin":
                        return redirect("admin_dashboard")

                else:
                    messages.error(request, "Verify your email first")
            else:
                messages.error(request, "Invalid credentials")

        except User.DoesNotExist:
            messages.error(request, "User not found")

    return render(request, "core/login.html")


def logout_view(request):
    logout(request)
    return redirect('login')


# =========================
# DASHBOARD
# =========================

@login_required
def dashboard(request):
    return render(request, "core/dashboard.html")


# =========================
# STUDY MODULE
# =========================

@login_required
def study_page(request):
    logs = StudyLog.objects.filter(user=request.user).order_by('date')

    dates = [str(log.date) for log in logs]
    hours = [float(log.hours) for log in logs]

    data = study_analysis(request.user)
    ml_data = predict_study_trend(hours)

    return render(request, 'core/study.html', {
        "data": data,
        "dates": json.dumps(dates),
        "hours": json.dumps(hours),
        "ml_pred": ml_data["prediction"],
        "ml_trend": ml_data["trend"]
    })


@login_required
def add_study(request):
    if request.method == "POST":
        subject = request.POST.get('subject')
        hours = request.POST.get('hours')

        try:
            hours = float(hours)
        except:
            return redirect('study_page')

        if hours <= 0:
            return redirect('study_page')

        StudyLog.objects.create(
            user=request.user,
            subject=subject,
            hours=hours
        )

    return redirect('study_page')


# =========================
# ATTENDANCE MODULE (TEACHER ONLY ENTRY)
# =========================

from .models import Attendance

@login_required
def attendance_page(request):
    records = Attendance.objects.filter(user=request.user)

    # Calculate percentage for each subject
    attendance_data = []

    for r in records:
        if r.total > 0:
            percent = (r.attended / r.total) * 100
        else:
            percent = 0

        attendance_data.append({
            "subject": r.subject.name,
            "attended": r.attended,
            "total": r.total,
            "percent": round(percent, 2)
        })

    return render(request, "core/attendance.html", {
        "attendance_data": attendance_data
    })


@login_required
def add_attendance(request):

    if not is_teacher(request.user):
        return redirect('dashboard')

    if request.method == "POST":

        subject_id = request.POST.get('subject')
        attended = request.POST.get('attended')
        total = request.POST.get('total')

        # 🔍 DEBUG (optional)
        print(subject_id, attended, total)

        try:
            subject = Subject.objects.get(id=subject_id)
            attended = int(attended)
            total = int(total)
        except Exception as e:
            print("ERROR:", e)
            return redirect('attendance_page')

        # 🚨 validation
        if total <= 0 or attended < 0 or attended > total:
            return redirect('attendance_page')

        # ✅ SAVE PROPERLY
        Attendance.objects.update_or_create(
            user=request.user,
            subject=subject,
            defaults={
                "attended": attended,
                "total": total
            }
        )

    return redirect('attendance_page')


# =========================
# HABIT MODULE
# =========================

@login_required
def habit_page(request):
    habits = Habit.objects.filter(user=request.user).order_by('date')

    dates = [str(h.date) for h in habits]
    status = [1 if h.completed else 0 for h in habits]

    data = habit_analysis(request.user)

    return render(request, 'core/habit.html', {
        "data": data,
        "dates": json.dumps(dates),
        "status": json.dumps(status)
    })


@login_required
def add_habit(request):
    if request.method == "POST":
        name = request.POST.get('name')
        completed = request.POST.get('completed') == 'on'

        if not name:
            return redirect('habit_page')

        Habit.objects.create(
            user=request.user,
            name=name,
            completed=completed
        )

    return redirect('habit_page')


# =========================
# RESUME MODULE
# =========================

@login_required
def resume_page(request):
    resume = Resume.objects.filter(user=request.user).last()

    score = 0
    feedback = []
    level = ""

    if resume:
        score, feedback, level = analyze_resume(resume.content)

    return render(request, 'core/resume.html', {
        "score": score,
        "feedback": feedback,
        "level": level
    })


@login_required
def add_resume(request):
    if request.method == "POST":
        content = request.POST.get('content', '')

        if content.strip():
            score, feedback, level = analyze_resume(content)

            Resume.objects.create(
                user=request.user,
                content=content,
                score=score
            )

    return redirect('resume_page')


# =========================
# FEEDBACK MODULE
# =========================

@login_required
def feedback_page(request):
    data = feedback_analysis(request.user)

    return render(request, 'core/feedback.html', {
        "data": data
    })


@login_required
def add_feedback(request):
    if request.method == "POST":
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')

        try:
            rating = int(rating)
        except:
            return redirect('feedback_page')

        if rating < 1 or rating > 5:
            return redirect('feedback_page')

        Feedback.objects.create(
            user=request.user,
            rating=rating,
            comment=comment
        )

    return redirect('feedback_page')


# =========================
# INSIGHTS (ML CORE)
# =========================

@login_required
def insights_page(request):

    study = study_analysis(request.user)
    attendance = attendance_risk(request.user)
    habit = habit_analysis(request.user)

    study_val = study.get("avg", 0) if isinstance(study, dict) else 0
    habit_val = habit.get("rate", 0) if isinstance(habit, dict) else 0

    if attendance:
        attendance_val = sum(a["percent"] for a in attendance) / len(attendance)
    else:
        attendance_val = 0

    ml_result = predict_risk(study_val, attendance_val, habit_val)

    return render(request, 'core/insights.html', {
        "result": ml_result["level"],
        "prob": ml_result["probability"],
        "reasons": ml_result["reasons"],
        "study": study,
        "attendance": attendance,
        "habit": habit
    })

def is_teacher(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile.role == 'teacher'

def verify_otp(request):
    if request.method == "POST":
        entered_otp = request.POST.get("otp")
        email = request.session.get("email")

        if not email:
            messages.error(request, "Session expired. Register again.")
            return redirect("register")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, "User not found")
            return redirect("register")

        otp_obj = OTP.objects.filter(user=user).last()

        if not otp_obj:
            messages.error(request, "No OTP found")
            return redirect("register")

        # ⏱️ Expiry check (5 min)
        if timezone.now() - otp_obj.created_at > timedelta(minutes=5):
            messages.error(request, "OTP expired")
            return redirect("register")

        # ✅ OTP MATCH
        if otp_obj.otp == entered_otp:
            user.is_active = True
            user.save()

            # Optional: delete OTP after use
            otp_obj.delete()

            messages.success(request, "Account verified successfully!")
            return redirect("login")

        else:
            messages.error(request, "Invalid OTP")

    return render(request, "core/verify_otp.html")

def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")

        try:
            user = User.objects.get(email=email)

            otp = str(random.randint(100000, 999999))
            OTP.objects.create(user=user, otp=otp)

            print("RESET OTP:", otp)  # debug

            send_mail(
                "Password Reset OTP",
                f"Your OTP is {otp}",
                "surendhar0110@gmail.com",
                [email],
                fail_silently=False,
            )

            request.session['reset_email'] = email
            return redirect('reset_otp')

        except User.DoesNotExist:
            messages.error(request, "Email not registered")

    return render(request, "core/forgot_password.html")

def reset_otp(request):
    if request.method == "POST":
        entered_otp = request.POST.get("otp")
        email = request.session.get("reset_email")

        if not email:
            messages.error(request, "Session expired")
            return redirect("forgot_password")

        user = User.objects.get(email=email)
        otp_obj = OTP.objects.filter(user=user).last()

        if not otp_obj:
            messages.error(request, "No OTP found")
            return redirect("forgot_password")

        if timezone.now() - otp_obj.created_at > timedelta(minutes=5):
            messages.error(request, "OTP expired")
            return redirect("forgot_password")

        if otp_obj.otp == entered_otp:
            return redirect("new_password")
        else:
            messages.error(request, "Invalid OTP")

    return render(request, "core/reset_otp.html")


def new_password(request):
    if request.method == "POST":
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        email = request.session.get("reset_email")

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("new_password")

        user = User.objects.get(email=email)
        user.set_password(password)
        user.save()

        messages.success(request, "Password reset successful")
        return redirect("login")

    return render(request, "core/new_password.html")



@login_required
def student_dashboard(request):
    return render(request, "core/student_dashboard.html")


@login_required
def teacher_dashboard(request):
    return render(request, "core/teacher_dashboard.html")


@login_required
def admin_dashboard(request):
    return render(request, "core/admin_dashboard.html")

def role_required(role):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.profile.role != role:
                return redirect("login")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

@login_required
@role_required('student')
def student_dashboard(request):
    return render(request, "core/student_dashboard.html")


@login_required
@role_required('teacher')
def teacher_dashboard(request):
    return render(request, "core/teacher_dashboard.html")


@login_required
@role_required('admin')
def admin_dashboard(request):
    return render(request, "core/admin_dashboard.html")