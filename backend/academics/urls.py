from django.urls import include, path
from rest_framework.routers import DefaultRouter

from accounts.views import TeacherViewSet

from .views import (
    AdminDashboardView,
    AdminTeacherAssignmentViewSet,
    SchoolClassViewSet,
    StudentViewSet,
    SubjectViewSet,
    TeacherAssignmentViewSet,
    TeacherDashboardView,
    TeacherStudentViewSet,
)

admin_router = DefaultRouter()
admin_router.register("teachers", TeacherViewSet, basename="admin-teachers")
admin_router.register("students", StudentViewSet, basename="admin-students")
admin_router.register("classes", SchoolClassViewSet, basename="admin-classes")
admin_router.register("subjects", SubjectViewSet, basename="admin-subjects")
admin_router.register(
    "teacher-assignments",
    AdminTeacherAssignmentViewSet,
    basename="admin-teacher-assignments",
)

teacher_router = DefaultRouter()
teacher_router.register("assignments", TeacherAssignmentViewSet, basename="teacher-assignments")
teacher_router.register("students", TeacherStudentViewSet, basename="teacher-students")

urlpatterns = [
    path("admin/dashboard/", AdminDashboardView.as_view(), name="admin-dashboard"),
    path("admin/", include(admin_router.urls)),
    path("teacher/dashboard/", TeacherDashboardView.as_view(), name="teacher-dashboard"),
    path("teacher/", include(teacher_router.urls)),
]
