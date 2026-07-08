from rest_framework import serializers

from academics.models import Student, TeacherAssignment

from .models import (
    AssessmentComponent,
    AssessmentSetup,
    Result,
    ResultComponentScore,
    ResultStatus,
)


class AssessmentComponentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssessmentComponent
        fields = ("id", "assessment_setup", "name", "max_mark", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_max_mark(self, value):
        if value <= 0:
            raise serializers.ValidationError("Maximum mark must be greater than 0.")
        return value


class AssessmentSetupSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source="teacher.name", read_only=True)
    school_class_name = serializers.CharField(source="school_class.name", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    components = AssessmentComponentSerializer(many=True, read_only=True)

    class Meta:
        model = AssessmentSetup
        fields = (
            "id",
            "teacher",
            "teacher_name",
            "school_class",
            "school_class_name",
            "subject",
            "subject_name",
            "term",
            "academic_year",
            "ca_weight",
            "exam_weight",
            "raw_exam_maximum",
            "components",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "teacher",
            "teacher_name",
            "school_class_name",
            "subject_name",
            "components",
            "created_at",
            "updated_at",
        )

    def validate_raw_exam_maximum(self, value):
        if value <= 0:
            raise serializers.ValidationError("Raw exam maximum must be greater than 0.")
        return value

    def validate(self, attrs):
        ca_weight = attrs.get("ca_weight", getattr(self.instance, "ca_weight", 50))
        exam_weight = attrs.get("exam_weight", getattr(self.instance, "exam_weight", 50))

        if ca_weight != 50 or exam_weight != 50:
            raise serializers.ValidationError("CA and exam weights must both be 50 for the MVP.")

        return attrs


class ResultComponentScoreSerializer(serializers.ModelSerializer):
    component_name = serializers.CharField(source="assessment_component.name", read_only=True)
    component_max_mark = serializers.DecimalField(
        source="assessment_component.max_mark",
        max_digits=7,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = ResultComponentScore
        fields = (
            "id",
            "result",
            "assessment_component",
            "component_name",
            "component_max_mark",
            "score",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "component_name", "component_max_mark", "created_at", "updated_at")

    def validate_score(self, value):
        if value < 0:
            raise serializers.ValidationError("Score cannot be negative.")
        return value

    def validate(self, attrs):
        result = attrs.get("result", getattr(self.instance, "result", None))
        assessment_component = attrs.get(
            "assessment_component",
            getattr(self.instance, "assessment_component", None),
        )
        score = attrs.get("score", getattr(self.instance, "score", None))

        if result and result.status != ResultStatus.DRAFT:
            raise serializers.ValidationError("Scores can only be edited while the result is a draft.")

        if result and assessment_component:
            if result.assessment_setup_id != assessment_component.assessment_setup_id:
                raise serializers.ValidationError(
                    "Component must belong to the result assessment setup."
                )

        if assessment_component and score is not None and score > assessment_component.max_mark:
            raise serializers.ValidationError(
                f"Score cannot exceed {assessment_component.max_mark} for {assessment_component.name}."
            )

        return attrs


class ResultSerializer(serializers.ModelSerializer):
    student_id = serializers.CharField(source="student.student_id", read_only=True)
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    school_class_name = serializers.CharField(source="school_class.name", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    teacher_name = serializers.CharField(source="teacher.name", read_only=True)
    component_scores = ResultComponentScoreSerializer(many=True, read_only=True)

    class Meta:
        model = Result
        fields = (
            "id",
            "student",
            "student_id",
            "student_name",
            "school_class",
            "school_class_name",
            "subject",
            "subject_name",
            "teacher",
            "teacher_name",
            "assessment_setup",
            "raw_ca_total",
            "raw_ca_maximum",
            "ca_score",
            "raw_exam_score",
            "raw_exam_maximum",
            "exam_score",
            "final_total",
            "grade",
            "term",
            "academic_year",
            "status",
            "component_scores",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "student_id",
            "student_name",
            "school_class_name",
            "subject_name",
            "teacher",
            "teacher_name",
            "component_scores",
            "raw_ca_total",
            "raw_ca_maximum",
            "ca_score",
            "exam_score",
            "final_total",
            "grade",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):
        request = self.context.get("request")
        status = attrs.get("status")
        is_teacher = (
            request
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == "teacher"
        )

        if is_teacher and self.instance and self.instance.status != ResultStatus.DRAFT:
            raise serializers.ValidationError("Only draft results can be edited.")

        if (
            is_teacher
            and status == ResultStatus.APPROVED
        ):
            raise serializers.ValidationError("Teachers cannot approve results.")

        student = attrs.get("student", getattr(self.instance, "student", None))
        school_class = attrs.get("school_class", getattr(self.instance, "school_class", None))
        subject = attrs.get("subject", getattr(self.instance, "subject", None))
        teacher = attrs.get("teacher", getattr(self.instance, "teacher", None))
        if not teacher and request and request.user.is_authenticated:
            teacher = request.user
        assessment_setup = attrs.get(
            "assessment_setup",
            getattr(self.instance, "assessment_setup", None),
        )
        raw_exam_score = attrs.get("raw_exam_score", getattr(self.instance, "raw_exam_score", None))
        raw_exam_maximum = attrs.get(
            "raw_exam_maximum",
            getattr(self.instance, "raw_exam_maximum", None),
        )

        if student and school_class and student.school_class_id != school_class.id:
            raise serializers.ValidationError("Student must belong to the selected class.")

        if assessment_setup:
            if school_class and assessment_setup.school_class_id != school_class.id:
                raise serializers.ValidationError("Assessment setup class does not match result class.")
            if subject and assessment_setup.subject_id != subject.id:
                raise serializers.ValidationError("Assessment setup subject does not match result subject.")

        if raw_exam_score is not None and raw_exam_score < 0:
            raise serializers.ValidationError("Raw exam score cannot be negative.")

        if raw_exam_maximum is not None and raw_exam_maximum <= 0:
            raise serializers.ValidationError("Raw exam maximum must be greater than 0.")

        if (
            raw_exam_score is not None
            and raw_exam_maximum is not None
            and raw_exam_score > raw_exam_maximum
        ):
            raise serializers.ValidationError("Raw exam score cannot exceed raw exam maximum.")

        if teacher and school_class and subject:
            is_assigned = TeacherAssignment.objects.filter(
                teacher=teacher,
                school_class=school_class,
                subject=subject,
            ).exists()
            if not is_assigned:
                raise serializers.ValidationError(
                    "Teacher is not assigned to this class and subject."
                )

        return attrs


class ResultApprovalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Result
        fields = ("id", "status")
        read_only_fields = ("id",)

    def validate_status(self, value):
        if value != ResultStatus.APPROVED:
            raise serializers.ValidationError("This endpoint can only approve results.")
        return value
