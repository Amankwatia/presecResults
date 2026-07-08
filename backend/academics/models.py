from django.conf import settings
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SchoolClass(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "school class"
        verbose_name_plural = "school classes"

    def __str__(self):
        return self.name


class Subject(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class Student(TimeStampedModel):
    student_id = models.CharField(max_length=50, unique=True)
    full_name = models.CharField(max_length=255)
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="students",
    )
    phone_number = models.CharField(max_length=30, blank=True, null=True)
    pin = models.CharField(max_length=128, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)

    class Meta:
        ordering = ("student_id",)

    def save(self, *args, **kwargs):
        if self.student_id:
            self.student_id = self.student_id.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student_id} - {self.full_name}"


class TeacherAssignment(TimeStampedModel):
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="teacher_assignments",
    )
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="teacher_assignments",
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="teacher_assignments",
    )

    class Meta:
        ordering = ("school_class__name", "subject__name", "teacher__name")
        constraints = [
            models.UniqueConstraint(
                fields=("teacher", "school_class", "subject"),
                name="unique_teacher_class_subject_assignment",
            )
        ]

    def __str__(self):
        return f"{self.teacher} - {self.school_class} - {self.subject}"
