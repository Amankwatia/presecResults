from dataclasses import dataclass
from decimal import Decimal

from .models import Result, ResultStatus


@dataclass(frozen=True)
class SubjectInsight:
    subject: str
    ca_score: Decimal
    exam_score: Decimal
    final_total: Decimal
    grade: str
    band: str
    comment: str


class ResultInsightService:
    """Build verified result insights without calling any AI provider."""

    @classmethod
    def approved_results_for_student(cls, student):
        return list(
            Result.objects.select_related("subject")
            .filter(student=student, status=ResultStatus.APPROVED)
            .order_by("subject__name")
        )

    @classmethod
    def build_student_insights(cls, student, results=None):
        approved_results = results if results is not None else cls.approved_results_for_student(student)
        subject_insights = [
            cls.build_subject_insight(result)
            for result in approved_results
        ]

        return {
            "student_id": student.student_id,
            "student_name": student.full_name,
            "class_name": student.school_class.name,
            "result_count": len(subject_insights),
            "average_final_total": cls.average_final_total(subject_insights),
            "subjects": subject_insights,
            "overall_comment": cls.build_overall_comment(subject_insights),
        }

    @classmethod
    def build_subject_insight(cls, result):
        band = cls.performance_band(result.final_total)
        return SubjectInsight(
            subject=result.subject.name,
            ca_score=result.ca_score,
            exam_score=result.exam_score,
            final_total=result.final_total,
            grade=result.grade,
            band=band,
            comment=cls.subject_comment(result.subject.name, band),
        )

    @classmethod
    def performance_band(cls, final_total):
        score = Decimal(str(final_total))
        if score >= 80:
            return "excellent"
        if score >= 70:
            return "very_good"
        if score >= 60:
            return "good"
        if score >= 50:
            return "satisfactory"
        if score >= 40:
            return "needs_support"
        return "urgent_support"

    @classmethod
    def subject_comment(cls, subject_name, band):
        comments = {
            "excellent": f"Excellent performance in {subject_name}. Keep maintaining this standard.",
            "very_good": f"Very good performance in {subject_name}. A little more practice can push this higher.",
            "good": f"Good performance in {subject_name}. Continue steady revision and practice.",
            "satisfactory": f"Satisfactory performance in {subject_name}. Focused revision can improve the result.",
            "needs_support": f"{subject_name} needs more support. Review weak areas and practise regularly.",
            "urgent_support": f"{subject_name} needs urgent attention. Extra guidance and consistent practice are recommended.",
        }
        return comments[band]

    @classmethod
    def average_final_total(cls, subject_insights):
        if not subject_insights:
            return Decimal("0.00")

        total = sum((insight.final_total for insight in subject_insights), Decimal("0"))
        return (total / len(subject_insights)).quantize(Decimal("0.01"))

    @classmethod
    def build_overall_comment(cls, subject_insights):
        if not subject_insights:
            return "No approved results are available for performance insights."

        average = cls.average_final_total(subject_insights)
        band = cls.performance_band(average)
        comments = {
            "excellent": "Overall performance is excellent. Maintain strong study habits.",
            "very_good": "Overall performance is very good. Keep working on small gaps.",
            "good": "Overall performance is good. Consistent revision can improve it further.",
            "satisfactory": "Overall performance is satisfactory. More focused study is recommended.",
            "needs_support": "Overall performance needs support. A clear study plan will help.",
            "urgent_support": "Overall performance needs urgent support. Immediate teacher or parent guidance is recommended.",
        }
        return comments[band]

    @classmethod
    def build_ai_prompt_context(cls, student, results=None):
        insights = cls.build_student_insights(student, results=results)
        subjects = [
            {
                "subject": insight.subject,
                "ca_score_out_of_50": str(insight.ca_score),
                "exam_score_out_of_50": str(insight.exam_score),
                "final_total_out_of_100": str(insight.final_total),
                "grade": insight.grade,
                "performance_band": insight.band,
            }
            for insight in insights["subjects"]
        ]

        return {
            "instruction": (
                "Use only this verified approved result data. Do not invent scores, "
                "grades, subjects, student details, or causes."
            ),
            "student": {
                "student_id": insights["student_id"],
                "student_name": insights["student_name"],
                "class_name": insights["class_name"],
            },
            "average_final_total": str(insights["average_final_total"]),
            "subjects": subjects,
        }
