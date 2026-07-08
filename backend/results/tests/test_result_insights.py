from decimal import Decimal

from django.test import TestCase

from accounts.models import User
from academics.models import SchoolClass, Student, Subject
from results.insights import ResultInsightService
from results.models import AssessmentSetup, Result, ResultStatus


class ResultInsightServiceTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="password",
            name="Mr Mensah",
            role=User.Roles.TEACHER,
        )
        self.school_class = SchoolClass.objects.create(name="Form 1A")
        self.student = Student.objects.create(
            student_id="SHS001",
            full_name="Kwame Mensah",
            school_class=self.school_class,
        )

    def create_result(self, subject_name, final_total, grade, status=ResultStatus.APPROVED):
        subject = Subject.objects.create(name=subject_name)
        setup = AssessmentSetup.objects.create(
            teacher=self.teacher,
            school_class=self.school_class,
            subject=subject,
            term="First Term",
            academic_year="2026/2027",
            raw_exam_maximum=80,
        )
        return Result.objects.create(
            student=self.student,
            school_class=self.school_class,
            subject=subject,
            teacher=self.teacher,
            assessment_setup=setup,
            raw_ca_total=78,
            raw_ca_maximum=100,
            ca_score=39,
            raw_exam_score=64,
            raw_exam_maximum=80,
            exam_score=40,
            final_total=final_total,
            grade=grade,
            term="First Term",
            academic_year="2026/2027",
            status=status,
        )

    def test_build_student_insights_uses_approved_results_only(self):
        self.create_result("Mathematics", 79, "B2")
        self.create_result("English", 45, "C5", status=ResultStatus.SUBMITTED)

        insights = ResultInsightService.build_student_insights(self.student)

        self.assertEqual(insights["student_id"], "SHS001")
        self.assertEqual(insights["result_count"], 1)
        self.assertEqual(insights["average_final_total"], Decimal("79.00"))
        self.assertEqual(insights["subjects"][0].subject, "Mathematics")
        self.assertEqual(insights["subjects"][0].band, "very_good")

    def test_performance_band_boundaries(self):
        boundaries = {
            80: "excellent",
            79: "very_good",
            70: "very_good",
            69: "good",
            50: "satisfactory",
            39: "urgent_support",
        }

        for score, band in boundaries.items():
            with self.subTest(score=score):
                self.assertEqual(ResultInsightService.performance_band(score), band)

    def test_ai_prompt_context_contains_guardrail_and_verified_scores(self):
        self.create_result("Mathematics", 79, "B2")

        context = ResultInsightService.build_ai_prompt_context(self.student)

        self.assertIn("Do not invent scores", context["instruction"])
        self.assertEqual(context["student"]["student_id"], "SHS001")
        self.assertEqual(context["subjects"][0]["subject"], "Mathematics")
        self.assertEqual(context["subjects"][0]["final_total_out_of_100"], "79.00")
        self.assertEqual(context["subjects"][0]["grade"], "B2")
