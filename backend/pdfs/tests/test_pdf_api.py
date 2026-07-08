from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from academics.models import SchoolClass, Student, Subject, TeacherAssignment
from results.models import (
    AssessmentComponent,
    AssessmentSetup,
    Result,
    ResultComponentScore,
    ResultStatus,
)
from results.services import ResultCalculationService


class PdfApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="password",
            name="Admin User",
            role=User.Roles.ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="password",
            name="Mr Mensah",
            role=User.Roles.TEACHER,
        )
        self.school_class = SchoolClass.objects.create(name="Form 1A")
        self.subject = Subject.objects.create(name="Mathematics")
        self.student = Student.objects.create(
            student_id="SHS001",
            full_name="Kwame Mensah",
            school_class=self.school_class,
        )
        TeacherAssignment.objects.create(
            teacher=self.teacher,
            school_class=self.school_class,
            subject=self.subject,
        )
        self.assessment_setup = AssessmentSetup.objects.create(
            teacher=self.teacher,
            school_class=self.school_class,
            subject=self.subject,
            term="First Term",
            academic_year="2026/2027",
            raw_exam_maximum=80,
        )
        components = [
            ("Individual work", 20, 16),
            ("Mid-term", 40, 30),
            ("Practicals", 30, 24),
            ("Group project", 10, 8),
        ]
        self.result = Result.objects.create(
            student=self.student,
            school_class=self.school_class,
            subject=self.subject,
            teacher=self.teacher,
            assessment_setup=self.assessment_setup,
            raw_exam_score=64,
            raw_exam_maximum=80,
            term="First Term",
            academic_year="2026/2027",
            status=ResultStatus.APPROVED,
        )
        for name, max_mark, score in components:
            component = AssessmentComponent.objects.create(
                assessment_setup=self.assessment_setup,
                name=name,
                max_mark=max_mark,
            )
            ResultComponentScore.objects.create(
                result=self.result,
                assessment_component=component,
                score=score,
            )
        ResultCalculationService.update_result(self.result)

    def test_admin_can_download_approved_result_pdf(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(reverse("result-pdf", args=[self.result.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))

    def test_draft_result_pdf_is_not_available(self):
        self.result.status = ResultStatus.DRAFT
        self.result.save(update_fields=["status"])
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(reverse("result-pdf", args=[self.result.id]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_student_results_pdf_uses_approved_results_only(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(reverse("student-results-pdf", args=[self.student.student_id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))
