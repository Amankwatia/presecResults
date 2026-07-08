from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from accounts.models import User
from accounts.permissions import IsAdminRole, IsTeacherRole
from results.models import Result, ResultStatus

from .models import SchoolClass, Student, Subject, TeacherAssignment
from .serializers import (
    SchoolClassSerializer,
    StudentSerializer,
    SubjectSerializer,
    TeacherAssignmentSerializer,
)


class AdminDashboardView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        data = {
            "total_teachers": User.objects.filter(role=User.Roles.TEACHER).count(),
            "total_students": Student.objects.count(),
            "total_classes": SchoolClass.objects.count(),
            "total_subjects": Subject.objects.count(),
            "total_results_entered": Result.objects.count(),
            "results_pending_approval": Result.objects.filter(
                status=ResultStatus.SUBMITTED
            ).count(),
        }
        return Response(data)


class TeacherDashboardView(APIView):
    permission_classes = [IsTeacherRole]

    def get(self, request):
        assignments = TeacherAssignment.objects.filter(teacher=request.user)
        results = Result.objects.filter(teacher=request.user)
        data = {
            "total_assignments": assignments.count(),
            "draft_results": results.filter(status=ResultStatus.DRAFT).count(),
            "submitted_results": results.filter(status=ResultStatus.SUBMITTED).count(),
            "approved_results": results.filter(status=ResultStatus.APPROVED).count(),
        }
        return Response(data)


class SchoolClassViewSet(ModelViewSet):
    queryset = SchoolClass.objects.all()
    serializer_class = SchoolClassSerializer
    permission_classes = [IsAdminRole]


class SubjectViewSet(ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [IsAdminRole]


class StudentViewSet(ModelViewSet):
    queryset = Student.objects.select_related("school_class")
    serializer_class = StudentSerializer
    permission_classes = [IsAdminRole]


class AdminTeacherAssignmentViewSet(ModelViewSet):
    queryset = TeacherAssignment.objects.select_related("teacher", "school_class", "subject")
    serializer_class = TeacherAssignmentSerializer
    permission_classes = [IsAdminRole]


class TeacherAssignmentViewSet(ReadOnlyModelViewSet):
    serializer_class = TeacherAssignmentSerializer
    permission_classes = [IsTeacherRole]

    def get_queryset(self):
        return TeacherAssignment.objects.select_related("teacher", "school_class", "subject").filter(
            teacher=self.request.user
        )


class TeacherStudentViewSet(ReadOnlyModelViewSet):
    serializer_class = StudentSerializer
    permission_classes = [IsTeacherRole]

    def get_queryset(self):
        assigned_class_ids = TeacherAssignment.objects.filter(
            teacher=self.request.user
        ).values_list("school_class_id", flat=True)
        queryset = Student.objects.select_related("school_class").filter(
            school_class_id__in=assigned_class_ids
        )

        school_class = self.request.query_params.get("school_class")
        if school_class:
            queryset = queryset.filter(school_class_id=school_class)

        return queryset
