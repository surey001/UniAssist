from django.contrib import admin
from .models import *
from .models import Subject
admin.site.register(StudyLog)
admin.site.register(Attendance)
admin.site.register(Habit)
admin.site.register(Resume)
admin.site.register(Feedback)
admin.site.register(Subject)