import re
from dataclasses import dataclass
from decimal import Decimal

from academics.models import Student
from pdfs.services import ResultSlipPdfService
from results.models import Result, ResultStatus

from .models import BotAccessLog


STUDENT_ID_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9_-]{2,49}$")

WELCOME_TEXT = """Welcome to the Student Result Bot.

Send your Student ID to check your result.
Example: SHS001

To receive PDF result slip, type:
PDF SHS001"""

INVALID_INPUT_TEXT = """Please enter a valid Student ID.

Example:
SHS001

To receive PDF:
PDF SHS001"""

DETAILS_PENDING_TEXT = """Detailed text breakdown will be added later.

For now, send your Student ID to receive your result summary.
Example: SHS001"""

UNSUPPORTED_COMMAND_TEXT = """Unsupported command.

Send /start for instructions or send your Student ID.
Example: SHS001"""


@dataclass(frozen=True)
class BotReply:
    text: str
    status: str
    response_type: str
    student_id: str = ""
    pdf_bytes: bytes | None = None
    filename: str = ""


class StudentResultLookupService:
    platform = BotAccessLog.Platforms.TELEGRAM

    @classmethod
    def handle_message(cls, message_text, chat_id=""):
        raw_text = (message_text or "").strip()
        normalized_command = " ".join(raw_text.split())
        upper_text = normalized_command.upper()

        if upper_text in {"/START", "START", "/HELP", "HELP"}:
            return cls._log_and_reply(
                student_id_input=raw_text,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.SUCCESS,
                response_type=BotAccessLog.ResponseTypes.TEXT,
                text=WELCOME_TEXT,
            )

        if upper_text.startswith("/"):
            return cls._log_and_reply(
                student_id_input=raw_text,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.ERROR,
                response_type=BotAccessLog.ResponseTypes.TEXT,
                text=UNSUPPORTED_COMMAND_TEXT,
            )

        if upper_text.startswith("PDF "):
            student_id = upper_text.removeprefix("PDF ").strip()
            return cls.lookup_pdf_result(student_id, chat_id=chat_id)

        if upper_text.startswith("DETAILS "):
            student_id = upper_text.removeprefix("DETAILS ").strip()
            return cls._log_and_reply(
                student_id_input=student_id,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.ERROR,
                response_type=BotAccessLog.ResponseTypes.TEXT,
                text=DETAILS_PENDING_TEXT,
            )

        student_id = upper_text
        if not cls.is_valid_student_id(student_id):
            return cls._log_and_reply(
                student_id_input=raw_text,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.ERROR,
                response_type=BotAccessLog.ResponseTypes.TEXT,
                text=INVALID_INPUT_TEXT,
            )

        return cls.lookup_text_result(student_id, chat_id=chat_id)

    @classmethod
    def lookup_text_result(cls, student_id, chat_id=""):
        normalized_student_id = (student_id or "").strip().upper()
        if not cls.is_valid_student_id(normalized_student_id):
            return cls._log_and_reply(
                student_id_input=student_id,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.ERROR,
                response_type=BotAccessLog.ResponseTypes.TEXT,
                text=INVALID_INPUT_TEXT,
            )

        student = Student.objects.select_related("school_class").filter(
            student_id=normalized_student_id
        ).first()
        if not student:
            return cls._log_and_reply(
                student_id_input=normalized_student_id,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.NOT_FOUND,
                response_type=BotAccessLog.ResponseTypes.TEXT,
                text="No student found for that Student ID.",
                student_id=normalized_student_id,
            )

        results = list(
            Result.objects.select_related("subject")
            .filter(student=student, status=ResultStatus.APPROVED)
            .order_by("subject__name")
        )
        if not results:
            return cls._log_and_reply(
                student_id_input=normalized_student_id,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.NO_RESULT,
                response_type=BotAccessLog.ResponseTypes.TEXT,
                text="No approved result is available for this Student ID yet.",
                student_id=normalized_student_id,
            )

        return cls._log_and_reply(
            student_id_input=normalized_student_id,
            chat_id=chat_id,
            status=BotAccessLog.Statuses.SUCCESS,
            response_type=BotAccessLog.ResponseTypes.TEXT,
            text=cls.format_text_result(student, results),
            student_id=normalized_student_id,
        )

    @classmethod
    def lookup_pdf_result(cls, student_id, chat_id=""):
        normalized_student_id = (student_id or "").strip().upper()
        if not cls.is_valid_student_id(normalized_student_id):
            return cls._log_and_reply(
                student_id_input=student_id,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.ERROR,
                response_type=BotAccessLog.ResponseTypes.PDF,
                text=INVALID_INPUT_TEXT,
            )

        student = Student.objects.select_related("school_class").filter(
            student_id=normalized_student_id
        ).first()
        if not student:
            return cls._log_and_reply(
                student_id_input=normalized_student_id,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.NOT_FOUND,
                response_type=BotAccessLog.ResponseTypes.PDF,
                text="No student found for that Student ID.",
                student_id=normalized_student_id,
            )

        results = list(
            Result.objects.select_related(
                "student",
                "school_class",
                "subject",
                "teacher",
                "assessment_setup",
            )
            .prefetch_related(
                "component_scores",
                "component_scores__assessment_component",
            )
            .filter(student=student, status=ResultStatus.APPROVED)
            .order_by("subject__name")
        )
        if not results:
            return cls._log_and_reply(
                student_id_input=normalized_student_id,
                chat_id=chat_id,
                status=BotAccessLog.Statuses.NO_RESULT,
                response_type=BotAccessLog.ResponseTypes.PDF,
                text="No approved result is available for this Student ID yet.",
                student_id=normalized_student_id,
            )

        return cls._log_and_reply(
            student_id_input=normalized_student_id,
            chat_id=chat_id,
            status=BotAccessLog.Statuses.SUCCESS,
            response_type=BotAccessLog.ResponseTypes.PDF,
            text="Result found. Your PDF result slip is attached.",
            student_id=normalized_student_id,
            pdf_bytes=ResultSlipPdfService.build_student_pdf(student, results),
            filename=ResultSlipPdfService.safe_filename(student.student_id),
        )

    @classmethod
    def is_valid_student_id(cls, student_id):
        return bool(STUDENT_ID_PATTERN.fullmatch(student_id or ""))

    @classmethod
    def format_text_result(cls, student, results):
        lines = [
            "Result found.",
            "",
            f"Student ID: {student.student_id}",
        ]

        if results:
            first_result = results[0]
            lines.extend(
                [
                    f"Term: {first_result.term}",
                    f"Academic Year: {first_result.academic_year}",
                ]
            )

        for result in results:
            lines.extend(
                [
                    "",
                    result.subject.name,
                    f"CA Score: {cls.format_number(result.ca_score)}/50",
                    f"Exam Score: {cls.format_number(result.exam_score)}/50",
                    f"Final Total: {cls.format_number(result.final_total)}/100",
                    f"Grade: {result.grade}",
                ]
            )

        return "\n".join(lines)

    @classmethod
    def format_number(cls, value):
        decimal_value = Decimal(str(value)).quantize(Decimal("0.01"))
        return f"{decimal_value:.2f}".rstrip("0").rstrip(".")

    @classmethod
    def _log_and_reply(
        cls,
        student_id_input,
        chat_id,
        status,
        response_type,
        text,
        student_id="",
        pdf_bytes=None,
        filename="",
    ):
        BotAccessLog.objects.create(
            platform=cls.platform,
            student_id_input=student_id_input or "",
            chat_id=str(chat_id or ""),
            status=status,
            response_type=response_type,
        )
        return BotReply(
            text=text,
            status=status,
            response_type=response_type,
            student_id=student_id,
            pdf_bytes=pdf_bytes,
            filename=filename,
        )


class TelegramTextResultService(StudentResultLookupService):
    platform = BotAccessLog.Platforms.TELEGRAM


class WhatsAppResultService(StudentResultLookupService):
    platform = BotAccessLog.Platforms.WHATSAPP
