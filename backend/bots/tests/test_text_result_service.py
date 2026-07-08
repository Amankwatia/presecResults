from django.test import TestCase

from accounts.models import User
from academics.models import SchoolClass, Student, Subject
from bots.models import BotAccessLog
from bots.services import TelegramTextResultService, WhatsAppResultService
from results.models import (
    AssessmentComponent,
    AssessmentSetup,
    Result,
    ResultComponentScore,
    ResultStatus,
)


class TelegramTextResultServiceTests(TestCase):
    def setUp(self):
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
        self.assessment_setup = AssessmentSetup.objects.create(
            teacher=self.teacher,
            school_class=self.school_class,
            subject=self.subject,
            term="First Term",
            academic_year="2026/2027",
            raw_exam_maximum=80,
        )

    def create_result(self, status=ResultStatus.APPROVED):
        result = Result.objects.create(
            student=self.student,
            school_class=self.school_class,
            subject=self.subject,
            teacher=self.teacher,
            assessment_setup=self.assessment_setup,
            raw_ca_total=78,
            raw_ca_maximum=100,
            ca_score=39,
            raw_exam_score=64,
            raw_exam_maximum=80,
            exam_score=40,
            final_total=79,
            grade="B2",
            term="First Term",
            academic_year="2026/2027",
            status=status,
        )
        components = [
            ("Individual work", 20, 16),
            ("Mid-term", 40, 30),
            ("Practicals", 30, 24),
            ("Group project", 10, 8),
        ]
        for name, max_mark, score in components:
            component = AssessmentComponent.objects.create(
                assessment_setup=self.assessment_setup,
                name=name,
                max_mark=max_mark,
            )
            ResultComponentScore.objects.create(
                result=result,
                assessment_component=component,
                score=score,
            )
        return result

    def test_student_id_returns_approved_text_result(self):
        self.create_result()

        reply = TelegramTextResultService.handle_message(" shs001 ", chat_id="123")

        self.assertEqual(reply.status, BotAccessLog.Statuses.SUCCESS)
        self.assertIn("Result found.", reply.text)
        self.assertIn("Student ID: SHS001", reply.text)
        self.assertIn("Mathematics", reply.text)
        self.assertIn("CA Score: 39/50", reply.text)
        self.assertIn("Exam Score: 40/50", reply.text)
        self.assertIn("Final Total: 79/100", reply.text)
        self.assertIn("Grade: B2", reply.text)
        self.assertEqual(BotAccessLog.objects.get().chat_id, "123")

    def test_unapproved_result_is_hidden(self):
        self.create_result(status=ResultStatus.SUBMITTED)

        reply = TelegramTextResultService.handle_message("SHS001")

        self.assertEqual(reply.status, BotAccessLog.Statuses.NO_RESULT)
        self.assertIn("No approved result", reply.text)

    def test_missing_student_is_logged_as_not_found(self):
        reply = TelegramTextResultService.handle_message("SHS404")

        self.assertEqual(reply.status, BotAccessLog.Statuses.NOT_FOUND)
        self.assertIn("No student found", reply.text)
        self.assertEqual(BotAccessLog.objects.get().student_id_input, "SHS404")

    def test_invalid_input_returns_helpful_message(self):
        reply = TelegramTextResultService.handle_message("hello there")

        self.assertEqual(reply.status, BotAccessLog.Statuses.ERROR)
        self.assertIn("Please enter a valid Student ID.", reply.text)

    def test_start_command_returns_welcome_message(self):
        reply = TelegramTextResultService.handle_message("/start")

        self.assertEqual(reply.status, BotAccessLog.Statuses.SUCCESS)
        self.assertIn("Welcome to the Student Result Bot.", reply.text)

    def test_pdf_command_returns_result_slip_pdf(self):
        self.create_result()

        reply = TelegramTextResultService.handle_message("PDF SHS001")

        self.assertEqual(reply.response_type, BotAccessLog.ResponseTypes.PDF)
        self.assertEqual(reply.status, BotAccessLog.Statuses.SUCCESS)
        self.assertIn("PDF result slip is attached", reply.text)
        self.assertEqual(reply.filename, "SHS001_result_slip.pdf")
        self.assertTrue(reply.pdf_bytes.startswith(b"%PDF"))

    def test_pdf_command_hides_unapproved_result(self):
        self.create_result(status=ResultStatus.SUBMITTED)

        reply = TelegramTextResultService.handle_message("PDF SHS001")

        self.assertEqual(reply.response_type, BotAccessLog.ResponseTypes.PDF)
        self.assertEqual(reply.status, BotAccessLog.Statuses.NO_RESULT)
        self.assertIsNone(reply.pdf_bytes)
        self.assertIn("No approved result", reply.text)

    def test_unknown_command_is_logged_as_error(self):
        reply = TelegramTextResultService.handle_message("/unknown")

        self.assertEqual(reply.status, BotAccessLog.Statuses.ERROR)
        self.assertIn("Unsupported command", reply.text)
        self.assertEqual(BotAccessLog.objects.get().student_id_input, "/unknown")

    def test_whatsapp_service_reuses_approved_text_lookup(self):
        self.create_result()

        reply = WhatsAppResultService.handle_message("shs001", chat_id="+233501234567")
        log = BotAccessLog.objects.get()

        self.assertEqual(reply.status, BotAccessLog.Statuses.SUCCESS)
        self.assertIn("Student ID: SHS001", reply.text)
        self.assertEqual(log.platform, BotAccessLog.Platforms.WHATSAPP)
        self.assertEqual(log.chat_id, "+233501234567")

    def test_whatsapp_service_reuses_pdf_lookup(self):
        self.create_result()

        reply = WhatsAppResultService.handle_message("PDF SHS001")
        log = BotAccessLog.objects.get()

        self.assertEqual(reply.status, BotAccessLog.Statuses.SUCCESS)
        self.assertEqual(reply.response_type, BotAccessLog.ResponseTypes.PDF)
        self.assertEqual(reply.filename, "SHS001_result_slip.pdf")
        self.assertTrue(reply.pdf_bytes.startswith(b"%PDF"))
        self.assertEqual(log.platform, BotAccessLog.Platforms.WHATSAPP)
