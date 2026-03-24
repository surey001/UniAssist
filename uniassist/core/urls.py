from django.urls import path
from . import views

urlpatterns = [

    # =========================
    # MAIN
    # =========================
    path('', views.dashboard, name='dashboard'),

    # =========================
    # AUTH
    # =========================
    path('login/', views.login_view, name='login'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('new-password/', views.new_password, name='new_password'),
    path('reset_otp/', views.reset_otp, name= 'reset_otp'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('teacher-dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # =========================
    # STUDY MODULE
    # =========================
    path('study/', views.study_page, name='study_page'),
    path('add-study/', views.add_study, name='add_study'),

    # =========================
    # ATTENDANCE MODULE
    # =========================
    path('attendance/', views.attendance_page, name='attendance_page'),
    path('add-attendance/', views.add_attendance, name='add_attendance'),

    # =========================
    # HABIT MODULE
    # =========================
    path('habit/', views.habit_page, name='habit_page'),
    path('add-habit/', views.add_habit, name='add_habit'),

    # =========================
    # RESUME MODULE
    # =========================
    path('resume/', views.resume_page, name='resume_page'),
    path('add-resume/', views.add_resume, name='add_resume'),

    # =========================
    # FEEDBACK MODULE
    # =========================
    path('feedback/', views.feedback_page, name='feedback_page'),
    path('add-feedback/', views.add_feedback, name='add_feedback'),

    # =========================
    # FINAL INSIGHTS
    # =========================
    path('insights/', views.insights_page, name='insights_page'),
]