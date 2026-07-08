from django.template.loader import render_to_string
from django.utils import timezone
from weasyprint import HTML


class ResultSlipPdfService:
    @classmethod
    def build_result_pdf(cls, result):
        html = render_to_string(
            "pdfs/result_slip.html",
            {
                "student": result.student,
                "school_class": result.school_class,
                "term": result.term,
                "academic_year": result.academic_year,
                "generated_at": timezone.now(),
                "results": [result],
            },
        )
        return HTML(string=html).write_pdf()

    @classmethod
    def build_student_pdf(cls, student, results):
        html = render_to_string(
            "pdfs/result_slip.html",
            {
                "student": student,
                "school_class": student.school_class,
                "term": results[0].term,
                "academic_year": results[0].academic_year,
                "generated_at": timezone.now(),
                "results": results,
            },
        )
        return HTML(string=html).write_pdf()

    @classmethod
    def safe_filename(cls, student_id):
        safe_student_id = "".join(
            character
            for character in student_id
            if character.isalnum() or character in ("-", "_")
        )
        return f"{safe_student_id}_result_slip.pdf"
