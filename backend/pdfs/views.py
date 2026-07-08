from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from accounts.models import User
from academics.models import Student
from results.models import Result, ResultStatus

from .services import ResultSlipPdfService


class ResultPdfView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        queryset = Result.objects.select_related(
            "student",
            "school_class",
            "subject",
            "teacher",
            "assessment_setup",
        ).prefetch_related(
            "component_scores",
            "component_scores__assessment_component",
        ).filter(status=ResultStatus.APPROVED)

        if request.user.role == User.Roles.TEACHER:
            queryset = queryset.filter(teacher=request.user)

        result = get_object_or_404(queryset, pk=pk)
        pdf_bytes = ResultSlipPdfService.build_result_pdf(result)
        filename = ResultSlipPdfService.safe_filename(result.student.student_id)

        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response


class StudentResultsPdfView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, student_id):
        student = get_object_or_404(
            Student.objects.select_related("school_class"),
            student_id=student_id.upper(),
        )
        queryset = Result.objects.select_related(
            "student",
            "school_class",
            "subject",
            "teacher",
            "assessment_setup",
        ).prefetch_related(
            "component_scores",
            "component_scores__assessment_component",
        ).filter(student=student, status=ResultStatus.APPROVED)

        if request.user.role == User.Roles.TEACHER:
            queryset = queryset.filter(teacher=request.user)

        results = list(queryset.order_by("subject__name"))
        if not results:
            return HttpResponse("No approved results available.", status=404)

        pdf_bytes = ResultSlipPdfService.build_student_pdf(student, results)
        filename = ResultSlipPdfService.safe_filename(student.student_id)

        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response
