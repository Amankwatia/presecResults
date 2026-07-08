from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from accounts.permissions import IsAdminRole, IsTeacherRole
from academics.models import TeacherAssignment

from .models import AssessmentComponent, AssessmentSetup, Result, ResultComponentScore, ResultStatus
from .serializers import (
    AssessmentComponentSerializer,
    AssessmentSetupSerializer,
    ResultComponentScoreSerializer,
    ResultSerializer,
)
from .services import ResultCalculationService


class AdminResultViewSet(ReadOnlyModelViewSet):
    queryset = Result.objects.select_related(
        "student",
        "school_class",
        "subject",
        "teacher",
        "assessment_setup",
    )
    serializer_class = ResultSerializer
    permission_classes = [IsAdminRole]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        result = self.get_object()

        if result.status != ResultStatus.SUBMITTED:
            raise ValidationError("Only submitted results can be approved.")

        result.status = ResultStatus.APPROVED
        result.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(result).data)


class TeacherAssessmentSetupViewSet(ModelViewSet):
    serializer_class = AssessmentSetupSerializer
    permission_classes = [IsTeacherRole]

    def get_queryset(self):
        return AssessmentSetup.objects.select_related(
            "teacher",
            "school_class",
            "subject",
        ).prefetch_related("components").filter(teacher=self.request.user)

    def _teacher_has_assignment(self, school_class, subject):
        return TeacherAssignment.objects.filter(
            teacher=self.request.user,
            school_class=school_class,
            subject=subject,
        ).exists()

    def perform_create(self, serializer):
        school_class = serializer.validated_data["school_class"]
        subject = serializer.validated_data["subject"]

        if not self._teacher_has_assignment(school_class, subject):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You are not assigned to this class and subject.")

        serializer.save(teacher=self.request.user)

    def perform_update(self, serializer):
        school_class = serializer.validated_data.get("school_class", serializer.instance.school_class)
        subject = serializer.validated_data.get("subject", serializer.instance.subject)

        if not self._teacher_has_assignment(school_class, subject):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You are not assigned to this class and subject.")

        serializer.save(teacher=self.request.user)


class TeacherAssessmentComponentViewSet(ModelViewSet):
    serializer_class = AssessmentComponentSerializer
    permission_classes = [IsTeacherRole]

    def get_queryset(self):
        return AssessmentComponent.objects.select_related(
            "assessment_setup",
            "assessment_setup__teacher",
        ).filter(assessment_setup__teacher=self.request.user)

    def perform_create(self, serializer):
        assessment_setup = serializer.validated_data["assessment_setup"]

        if assessment_setup.teacher_id != self.request.user.id:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You can only add components to your own assessment setups.")

        serializer.save()

    def perform_update(self, serializer):
        assessment_setup = serializer.validated_data.get(
            "assessment_setup",
            serializer.instance.assessment_setup,
        )

        if assessment_setup.teacher_id != self.request.user.id:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You can only update components for your own assessment setups.")

        serializer.save()


class TeacherResultViewSet(ModelViewSet):
    serializer_class = ResultSerializer
    permission_classes = [IsTeacherRole]

    def get_queryset(self):
        return Result.objects.select_related(
            "student",
            "school_class",
            "subject",
            "teacher",
            "assessment_setup",
        ).prefetch_related("component_scores").filter(teacher=self.request.user)

    def perform_create(self, serializer):
        result = serializer.save(teacher=self.request.user)
        ResultCalculationService.update_result(result)

    def perform_update(self, serializer):
        result = serializer.save(teacher=self.request.user)
        ResultCalculationService.update_result(result)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        result = self.get_object()

        if result.status != ResultStatus.DRAFT:
            raise ValidationError("Only draft results can be submitted.")

        setup_component_count = result.assessment_setup.components.count()
        score_count = result.component_scores.count()

        if setup_component_count == 0 or score_count < setup_component_count:
            raise ValidationError("Enter all component scores before submitting.")

        result.status = ResultStatus.SUBMITTED
        result.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(result).data, status=status.HTTP_200_OK)


class TeacherResultComponentScoreViewSet(ModelViewSet):
    serializer_class = ResultComponentScoreSerializer
    permission_classes = [IsTeacherRole]

    def get_queryset(self):
        return ResultComponentScore.objects.select_related(
            "result",
            "result__teacher",
            "assessment_component",
            "assessment_component__assessment_setup",
        ).filter(result__teacher=self.request.user)

    def _teacher_owns_score_context(self, result, assessment_component):
        return (
            result.teacher_id == self.request.user.id
            and assessment_component.assessment_setup_id == result.assessment_setup_id
            and assessment_component.assessment_setup.teacher_id == self.request.user.id
        )

    def perform_create(self, serializer):
        result = serializer.validated_data["result"]
        assessment_component = serializer.validated_data["assessment_component"]

        if not self._teacher_owns_score_context(result, assessment_component):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You can only save component scores for your own results.")

        score = serializer.save()
        ResultCalculationService.update_result(score.result)

    def perform_update(self, serializer):
        result = serializer.validated_data.get("result", serializer.instance.result)
        assessment_component = serializer.validated_data.get(
            "assessment_component",
            serializer.instance.assessment_component,
        )

        if not self._teacher_owns_score_context(result, assessment_component):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You can only update component scores for your own results.")

        score = serializer.save()
        ResultCalculationService.update_result(score.result)
