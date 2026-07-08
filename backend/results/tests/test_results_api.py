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


class ResultsApiTests(APITestCase):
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

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_teacher_can_create_assessment_setup_for_assigned_subject(self):
        subject = Subject.objects.create(name="English")
        TeacherAssignment.objects.create(
            teacher=self.teacher,
            school_class=self.school_class,
            subject=subject,
        )
        self.authenticate(self.teacher)

        response = self.client.post(
            reverse("teacher-assessment-setups-list"),
            {
                "school_class": self.school_class.id,
                "subject": subject.id,
                "term": "First Term",
                "academic_year": "2026/2027",
                "raw_exam_maximum": "80.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["teacher"], self.teacher.id)

    def test_teacher_can_create_default_assessment_components(self):
        self.authenticate(self.teacher)
        components = [
            ("Individual work", "20.00"),
            ("Mid-term", "40.00"),
            ("Practicals", "30.00"),
            ("Group project", "10.00"),
        ]

        for name, max_mark in components:
            response = self.client.post(
                reverse("teacher-assessment-components-list"),
                {
                    "assessment_setup": self.assessment_setup.id,
                    "name": name,
                    "max_mark": max_mark,
                },
                format="json",
            )
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertEqual(
            AssessmentComponent.objects.filter(assessment_setup=self.assessment_setup).count(),
            4,
        )

    def test_teacher_can_create_result_and_component_scores(self):
        self.authenticate(self.teacher)
        component = AssessmentComponent.objects.create(
            assessment_setup=self.assessment_setup,
            name="Individual work",
            max_mark=20,
        )

        result_response = self.client.post(
            reverse("teacher-results-list"),
            {
                "student": self.student.id,
                "school_class": self.school_class.id,
                "subject": self.subject.id,
                "assessment_setup": self.assessment_setup.id,
                "raw_exam_score": "64.00",
                "raw_exam_maximum": "80.00",
                "term": "First Term",
                "academic_year": "2026/2027",
            },
            format="json",
        )
        self.assertEqual(result_response.status_code, status.HTTP_201_CREATED)

        score_response = self.client.post(
            reverse("teacher-result-component-scores-list"),
            {
                "result": result_response.data["id"],
                "assessment_component": component.id,
                "score": "16.00",
            },
            format="json",
        )
        self.assertEqual(score_response.status_code, status.HTTP_201_CREATED)

    def test_result_calculation_matches_project_example(self):
        self.authenticate(self.teacher)
        components = [
            ("Individual work", "20.00", "16.00"),
            ("Mid-term", "40.00", "30.00"),
            ("Practicals", "30.00", "24.00"),
            ("Group project", "10.00", "8.00"),
        ]
        created_components = []

        for name, max_mark, _score in components:
            created_components.append(
                AssessmentComponent.objects.create(
                    assessment_setup=self.assessment_setup,
                    name=name,
                    max_mark=max_mark,
                )
            )

        result_response = self.client.post(
            reverse("teacher-results-list"),
            {
                "student": self.student.id,
                "school_class": self.school_class.id,
                "subject": self.subject.id,
                "assessment_setup": self.assessment_setup.id,
                "raw_exam_score": "64.00",
                "raw_exam_maximum": "80.00",
                "term": "First Term",
                "academic_year": "2026/2027",
            },
            format="json",
        )
        self.assertEqual(result_response.status_code, status.HTTP_201_CREATED)
        result_id = result_response.data["id"]

        for component, (_name, _max_mark, score) in zip(created_components, components):
            response = self.client.post(
                reverse("teacher-result-component-scores-list"),
                {
                    "result": result_id,
                    "assessment_component": component.id,
                    "score": score,
                },
                format="json",
            )
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        result = Result.objects.get(id=result_id)
        self.assertEqual(result.raw_ca_total, 78)
        self.assertEqual(result.raw_ca_maximum, 100)
        self.assertEqual(result.ca_score, 39)
        self.assertEqual(result.exam_score, 40)
        self.assertEqual(result.final_total, 79)
        self.assertEqual(result.grade, "B2")

    def test_grade_boundaries(self):
        boundaries = {
            80: "A1",
            79: "B2",
            70: "B2",
            69: "B3",
            50: "C4",
            29: "F9",
        }

        for score, grade in boundaries.items():
            with self.subTest(score=score):
                self.assertEqual(ResultCalculationService.calculate_grade(score), grade)

    def test_component_score_cannot_exceed_component_maximum(self):
        self.authenticate(self.teacher)
        component = AssessmentComponent.objects.create(
            assessment_setup=self.assessment_setup,
            name="Individual work",
            max_mark=20,
        )
        result = Result.objects.create(
            student=self.student,
            school_class=self.school_class,
            subject=self.subject,
            teacher=self.teacher,
            assessment_setup=self.assessment_setup,
            raw_exam_score=64,
            raw_exam_maximum=80,
            term="First Term",
            academic_year="2026/2027",
        )

        response = self.client.post(
            reverse("teacher-result-component-scores-list"),
            {
                "result": result.id,
                "assessment_component": component.id,
                "score": "21.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_teacher_cannot_add_component_to_another_teachers_setup(self):
        other_teacher = User.objects.create_user(
            email="other@example.com",
            password="password",
            name="Other Teacher",
            role=User.Roles.TEACHER,
        )
        other_setup = AssessmentSetup.objects.create(
            teacher=other_teacher,
            school_class=self.school_class,
            subject=self.subject,
            term="Second Term",
            academic_year="2026/2027",
            raw_exam_maximum=80,
        )

        self.authenticate(self.teacher)
        response = self.client.post(
            reverse("teacher-assessment-components-list"),
            {
                "assessment_setup": other_setup.id,
                "name": "Individual work",
                "max_mark": "20.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_teacher_cannot_create_approved_result(self):
        self.authenticate(self.teacher)

        response = self.client.post(
            reverse("teacher-results-list"),
            {
                "student": self.student.id,
                "school_class": self.school_class.id,
                "subject": self.subject.id,
                "assessment_setup": self.assessment_setup.id,
                "term": "First Term",
                "academic_year": "2026/2027",
                "status": ResultStatus.APPROVED,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_can_approve_submitted_result(self):
        result = Result.objects.create(
            student=self.student,
            school_class=self.school_class,
            subject=self.subject,
            teacher=self.teacher,
            assessment_setup=self.assessment_setup,
            term="First Term",
            academic_year="2026/2027",
            status=ResultStatus.SUBMITTED,
        )
        self.authenticate(self.admin)

        response = self.client.post(reverse("admin-results-approve", args=[result.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        result.refresh_from_db()
        self.assertEqual(result.status, ResultStatus.APPROVED)

    def test_admin_cannot_approve_draft_result(self):
        result = Result.objects.create(
            student=self.student,
            school_class=self.school_class,
            subject=self.subject,
            teacher=self.teacher,
            assessment_setup=self.assessment_setup,
            term="First Term",
            academic_year="2026/2027",
            status=ResultStatus.DRAFT,
        )
        self.authenticate(self.admin)

        response = self.client.post(reverse("admin-results-approve", args=[result.id]))

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_teacher_can_submit_complete_draft_result(self):
        components = [
            AssessmentComponent.objects.create(
                assessment_setup=self.assessment_setup,
                name="Individual work",
                max_mark=20,
            ),
            AssessmentComponent.objects.create(
                assessment_setup=self.assessment_setup,
                name="Mid-term",
                max_mark=40,
            ),
        ]
        result = Result.objects.create(
            student=self.student,
            school_class=self.school_class,
            subject=self.subject,
            teacher=self.teacher,
            assessment_setup=self.assessment_setup,
            raw_exam_score=64,
            raw_exam_maximum=80,
            term="First Term",
            academic_year="2026/2027",
            status=ResultStatus.DRAFT,
        )
        for component in components:
            ResultComponentScore.objects.create(
                result=result,
                assessment_component=component,
                score=10,
            )
        self.authenticate(self.teacher)

        response = self.client.post(reverse("teacher-results-submit", args=[result.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        result.refresh_from_db()
        self.assertEqual(result.status, ResultStatus.SUBMITTED)

    def test_teacher_cannot_submit_incomplete_result(self):
        AssessmentComponent.objects.create(
            assessment_setup=self.assessment_setup,
            name="Individual work",
            max_mark=20,
        )
        result = Result.objects.create(
            student=self.student,
            school_class=self.school_class,
            subject=self.subject,
            teacher=self.teacher,
            assessment_setup=self.assessment_setup,
            term="First Term",
            academic_year="2026/2027",
            status=ResultStatus.DRAFT,
        )
        self.authenticate(self.teacher)

        response = self.client.post(reverse("teacher-results-submit", args=[result.id]))

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_teacher_cannot_edit_submitted_result_or_scores(self):
        component = AssessmentComponent.objects.create(
            assessment_setup=self.assessment_setup,
            name="Individual work",
            max_mark=20,
        )
        result = Result.objects.create(
            student=self.student,
            school_class=self.school_class,
            subject=self.subject,
            teacher=self.teacher,
            assessment_setup=self.assessment_setup,
            raw_exam_score=64,
            raw_exam_maximum=80,
            term="First Term",
            academic_year="2026/2027",
            status=ResultStatus.SUBMITTED,
        )
        score_record = ResultComponentScore.objects.create(
            result=result,
            assessment_component=component,
            score=16,
        )
        self.authenticate(self.teacher)

        result_response = self.client.patch(
            reverse("teacher-results-detail", args=[result.id]),
            {"raw_exam_score": "70.00"},
            format="json",
        )
        score_response = self.client.patch(
            reverse("teacher-result-component-scores-detail", args=[score_record.id]),
            {"score": "17.00"},
            format="json",
        )

        self.assertEqual(result_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(score_response.status_code, status.HTTP_400_BAD_REQUEST)
