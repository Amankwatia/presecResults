from rest_framework.permissions import BasePermission

from .models import User


class IsAdminRole(BasePermission):
    message = "Only admin users can access this resource."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Roles.ADMIN
        )


class IsTeacherRole(BasePermission):
    message = "Only teacher users can access this resource."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Roles.TEACHER
        )
