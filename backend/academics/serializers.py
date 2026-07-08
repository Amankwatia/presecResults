from rest_framework import serializers

from accounts.models import User

from .models import SchoolClass, Student, Subject, TeacherAssignment


class SchoolClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchoolClass
        fields = ("id", "name", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ("id", "name", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class StudentSerializer(serializers.ModelSerializer):
    school_class_name = serializers.CharField(source="school_class.name", read_only=True)

    class Meta:
        model = Student
        fields = (
            "id",
            "student_id",
            "full_name",
            "school_class",
            "school_class_name",
            "phone_number",
            "pin",
            "date_of_birth",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "school_class_name", "created_at", "updated_at")
        extra_kwargs = {"pin": {"write_only": True, "required": False}}


class TeacherAssignmentSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source="teacher.name", read_only=True)
    teacher_email = serializers.EmailField(source="teacher.email", read_only=True)
    school_class_name = serializers.CharField(source="school_class.name", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)

    class Meta:
        model = TeacherAssignment
        fields = (
            "id",
            "teacher",
            "teacher_name",
            "teacher_email",
            "school_class",
            "school_class_name",
            "subject",
            "subject_name",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "teacher_name",
            "teacher_email",
            "school_class_name",
            "subject_name",
            "created_at",
            "updated_at",
        )

    def validate_teacher(self, teacher):
        if teacher.role != User.Roles.TEACHER:
            raise serializers.ValidationError("Selected user must have the teacher role.")
        return teacher
