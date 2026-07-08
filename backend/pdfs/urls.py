from django.urls import path

from .views import ResultPdfView, StudentResultsPdfView

urlpatterns = [
    path("results/<int:pk>/pdf/", ResultPdfView.as_view(), name="result-pdf"),
    path("students/<str:student_id>/results/pdf/", StudentResultsPdfView.as_view(), name="student-results-pdf"),
]
