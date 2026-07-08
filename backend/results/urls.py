from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AdminResultViewSet,
    TeacherAssessmentComponentViewSet,
    TeacherAssessmentSetupViewSet,
    TeacherResultComponentScoreViewSet,
    TeacherResultViewSet,
)

admin_router = DefaultRouter()
admin_router.register("results", AdminResultViewSet, basename="admin-results")

teacher_router = DefaultRouter()
teacher_router.register(
    "assessment-setups",
    TeacherAssessmentSetupViewSet,
    basename="teacher-assessment-setups",
)
teacher_router.register(
    "assessment-components",
    TeacherAssessmentComponentViewSet,
    basename="teacher-assessment-components",
)
teacher_router.register("results", TeacherResultViewSet, basename="teacher-results")
teacher_router.register(
    "result-component-scores",
    TeacherResultComponentScoreViewSet,
    basename="teacher-result-component-scores",
)

urlpatterns = [
    path("admin/", include(admin_router.urls)),
    path("teacher/", include(teacher_router.urls)),
]
