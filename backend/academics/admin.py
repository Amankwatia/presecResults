from django.contrib import admin

from .models import SchoolClass, Student, Subject, TeacherAssignment


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at", "updated_at")
    search_fields = ("name",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at", "updated_at")
    search_fields = ("name",)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id", "full_name", "school_class", "phone_number")
    list_filter = ("school_class",)
    search_fields = ("student_id", "full_name")


@admin.register(TeacherAssignment)
class TeacherAssignmentAdmin(admin.ModelAdmin):
    list_display = ("teacher", "school_class", "subject", "created_at")
    list_filter = ("school_class", "subject")
    search_fields = ("teacher__name", "teacher__email", "school_class__name", "subject__name")
