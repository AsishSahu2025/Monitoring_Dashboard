from rest_framework.permissions import BasePermission


def get_user_role(user):

    if not user or not user.is_authenticated:
        return None

    if not user.is_active:
        return None

    try:
        profile = user.profile
    except Exception:
        return None

    if not profile.is_active:
        return None

    return profile.role


class IsAdminRole(BasePermission):

    message = "Only Admin users can access this resource."

    def has_permission(self, request, view):

        return get_user_role(request.user) == "ADMIN"


class IsEngineerRole(BasePermission):

    message = "Only Engineer users can access this resource."

    def has_permission(self, request, view):

        return get_user_role(request.user) == "ENGINEER"


class IsAdminOrEngineer(BasePermission):

    message = "You do not have permission to access this resource."

    def has_permission(self, request, view):

        return get_user_role(request.user) in [
            "ADMIN",
            "ENGINEER",
        ]


class IsActiveProfile(BasePermission):

    message = "Your account is inactive."

    def has_permission(self, request, view):

        return get_user_role(request.user) is not None
