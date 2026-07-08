from django.conf import settings
from django.db import models

from academics.models import SchoolClass, Student, Subject, TimeStampedModel


class TermChoices(models.TextChoices):
    FIRST = "First Term", "First Term"
    SECOND = "Second Term", "Second Term"
    THIRD = "Third Term", "Third Term"


class AssessmentSetup(TimeStampedModel):
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assessment_setups",
    )
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="assessment_setups",
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="assessment_setups",
    )
    term = models.CharField(max_length=20, choices=TermChoices.choices)
    academic_year = models.CharField(max_length=20)
    ca_weight = models.DecimalField(max_digits=5, decimal_places=2, default=50)
    exam_weight = models.DecimalField(max_digits=5, decimal_places=2, default=50)
    raw_exam_maximum = models.DecimalField(max_digits=7, decimal_places=2)

    class Meta:
        ordering = ("-academic_year", "term", "school_class__name", "subject__name")
        constraints = [
            models.UniqueConstraint(
                fields=("school_class", "subject", "term", "academic_year"),
                name="unique_assessment_setup_per_class_subject_term_year",
            )
        ]

    def __str__(self):
        return f"{self.school_class} - {self.subject} - {self.term} {self.academic_year}"


class AssessmentComponent(TimeStampedModel):
    assessment_setup = models.ForeignKey(
        AssessmentSetup,
        on_delete=models.CASCADE,
        related_name="components",
    )
    name = models.CharField(max_length=100)
    max_mark = models.DecimalField(max_digits=7, decimal_places=2)

    class Meta:
        ordering = ("id",)
        constraints = [
            models.UniqueConstraint(
                fields=("assessment_setup", "name"),
                name="unique_component_name_per_assessment_setup",
            )
        ]

    def __str__(self):
        return f"{self.assessment_setup} - {self.name}"


class ResultStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    SUBMITTED = "submitted", "Submitted"
    APPROVED = "approved", "Approved"


class Result(TimeStampedModel):
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="results")
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="results",
    )
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="results")
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="results",
    )
    assessment_setup = models.ForeignKey(
        AssessmentSetup,
        on_delete=models.PROTECT,
        related_name="results",
    )
    raw_ca_total = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    raw_ca_maximum = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    ca_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    raw_exam_score = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    raw_exam_maximum = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    exam_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    final_total = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    grade = models.CharField(max_length=2, blank=True)
    term = models.CharField(max_length=20, choices=TermChoices.choices)
    academic_year = models.CharField(max_length=20)
    status = models.CharField(
        max_length=20,
        choices=ResultStatus.choices,
        default=ResultStatus.DRAFT,
    )

    class Meta:
        ordering = ("student__student_id", "subject__name")
        constraints = [
            models.UniqueConstraint(
                fields=("student", "school_class", "subject", "term", "academic_year"),
                name="unique_result_per_student_subject_term_year",
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.subject} - {self.term} {self.academic_year}"


class ResultComponentScore(TimeStampedModel):
    result = models.ForeignKey(
        Result,
        on_delete=models.CASCADE,
        related_name="component_scores",
    )
    assessment_component = models.ForeignKey(
        AssessmentComponent,
        on_delete=models.PROTECT,
        related_name="result_scores",
    )
    score = models.DecimalField(max_digits=7, decimal_places=2)

    class Meta:
        ordering = ("assessment_component__id",)
        constraints = [
            models.UniqueConstraint(
                fields=("result", "assessment_component"),
                name="unique_score_per_result_component",
            )
        ]

    def __str__(self):
        return f"{self.result} - {self.assessment_component.name}: {self.score}"
