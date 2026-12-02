from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from accounts.models import UserProfile, ControllerAssignment
from accounts.serializers import (
    LoginSerializer,
    UserProfileSerializer,
    EngineerCreateSerializer,
    EngineerUpdateSerializer,
    ControllerAssignmentSerializer,
    ChangePasswordSerializer,
)
from accounts.permissions import (
    IsAdminRole,
    IsActiveProfile,
)
from accounts.utils import get_accessible_controllers

User = get_user_model()


# =========================================================
#                           LOGIN
# =========================================================


class LoginAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]

        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if not user or not user.is_active:
            return Response(
                {
                    "success": False,
                    "message": "Invalid username or password.",
                    "data": None,
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            profile = user.profile
        except UserProfile.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "User profile not found.",
                    "data": None,
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if not profile.is_active:
            return Response(
                {
                    "success": False,
                    "message": "Your account is inactive.",
                    "data": None,
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "success": True,
                "message": "Login successful.",
                "data": {
                    "user_id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": profile.role,
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                },
            },
            status=status.HTTP_200_OK,
        )


# =========================================================
#                           LOGOUT
# =========================================================


class LogoutAPIView(APIView):

    permission_classes = [IsAuthenticated, IsActiveProfile]

    def post(self, request):

        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {
                    "success": False,
                    "message": "Refresh token is required.",
                    "data": None,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response(
                {
                    "success": True,
                    "message": "Logout successful.",
                    "data": None,
                },
                status=status.HTTP_200_OK,
            )

        except TokenError:
            return Response(
                {
                    "success": False,
                    "message": "Invalid or expired refresh token.",
                    "data": None,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )


# =========================================================
#                   REFRESH ACCESS TOKEN
# =========================================================


class RefreshTokenAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {
                    "success": False,
                    "message": "Refresh token is required.",
                    "data": None,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            refresh = RefreshToken(refresh_token)

            return Response(
                {
                    "success": True,
                    "message": "Access token refreshed successfully.",
                    "data": {
                        "access": str(refresh.access_token),
                    },
                },
                status=status.HTTP_200_OK,
            )

        except TokenError:
            return Response(
                {
                    "success": False,
                    "message": "Invalid or expired refresh token.",
                    "data": None,
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )


# =========================================================
#                       MY PROFILE
# =========================================================


class MyProfileAPIView(APIView):

    permission_classes = [IsAuthenticated, IsActiveProfile]

    def get(self, request):

        serializer = UserProfileSerializer(request.user.profile)

        return Response(
            {
                "success": True,
                "message": "Profile retrieved successfully.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


# =========================================================
#                       CHANGE PASSWORD
# =========================================================


class ChangePasswordAPIView(APIView):

    permission_classes = [IsAuthenticated, IsActiveProfile]

    def post(self, request):

        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user

        old_password = serializer.validated_data["old_password"]
        new_password = serializer.validated_data["new_password"]

        if not user.check_password(old_password):
            return Response(
                {
                    "success": False,
                    "message": "Current password is incorrect.",
                    "data": None,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            validate_password(new_password, user)
        except DjangoValidationError as error:
            raise ValidationError(
                {
                    "new_password": list(error.messages),
                }
            )

        user.set_password(new_password)
        user.save(update_fields=["password"])

        return Response(
            {
                "success": True,
                "message": "Password changed successfully. Please log in again.",
                "data": None,
            },
            status=status.HTTP_200_OK,
        )


# =========================================================
# ENGINEER LIST AND CREATE
# ADMIN ONLY
# =========================================================


class EngineerListCreateAPIView(APIView):

    permission_classes = [IsAuthenticated, IsActiveProfile, IsAdminRole]

    def get(self, request):

        engineers = (
            UserProfile.objects.filter(role=UserProfile.Role.ENGINEER)
            .select_related("user")
            .order_by("-created_at")
        )

        serializer = UserProfileSerializer(
            engineers,
            many=True,
        )

        return Response(
            {
                "success": True,
                "message": "Engineers retrieved successfully.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):

        serializer = EngineerCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        try:
            validate_password(data["password"])
        except DjangoValidationError as error:
            raise ValidationError(
                {
                    "password": list(error.messages),
                }
            )

        user = User.objects.create_user(
            username=data["username"],
            email=data.get("email", ""),
            password=data["password"],
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            is_active=True,
            is_staff=False,
            is_superuser=False,
        )

        profile = UserProfile.objects.create(
            user=user,
            role=UserProfile.Role.ENGINEER,
            phone_number=data.get("phone_number", ""),
            designation=data.get("designation", ""),
            is_active=True,
        )

        return Response(
            {
                "success": True,
                "message": "Engineer created successfully.",
                "data": UserProfileSerializer(profile).data,
            },
            status=status.HTTP_201_CREATED,
        )


# =========================================================
# ENGINEER DETAIL, UPDATE AND DEACTIVATE
# ADMIN ONLY
# =========================================================


class EngineerDetailAPIView(APIView):

    permission_classes = [IsAuthenticated, IsActiveProfile, IsAdminRole]

    def get_engineer(self, engineer_id):

        try:
            return UserProfile.objects.select_related("user").get(
                id=engineer_id,
                role=UserProfile.Role.ENGINEER,
            )
        except UserProfile.DoesNotExist:
            return None

    def get(self, request, engineer_id):

        profile = self.get_engineer(engineer_id)

        if not profile:
            return Response(
                {
                    "success": False,
                    "message": "Engineer not found.",
                    "data": None,
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "success": True,
                "message": "Engineer retrieved successfully.",
                "data": UserProfileSerializer(profile).data,
            },
            status=status.HTTP_200_OK,
        )

    def put(self, request, engineer_id):

        profile = self.get_engineer(engineer_id)

        if not profile:
            return Response(
                {
                    "success": False,
                    "message": "Engineer not found.",
                    "data": None,
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = EngineerUpdateSerializer(
            profile,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        user = profile.user

        if "email" in data:
            user.email = data["email"]

        if "first_name" in data:
            user.first_name = data["first_name"]

        if "last_name" in data:
            user.last_name = data["last_name"]

        if "is_active" in data:
            user.is_active = data["is_active"]
            profile.is_active = data["is_active"]

        if "phone_number" in data:
            profile.phone_number = data["phone_number"]

        if "designation" in data:
            profile.designation = data["designation"]

        user.save()
        profile.save()

        if not profile.is_active:
            ControllerAssignment.objects.filter(
                engineer=user,
                is_active=True,
            ).update(is_active=False)

        return Response(
            {
                "success": True,
                "message": "Engineer updated successfully.",
                "data": UserProfileSerializer(profile).data,
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request, engineer_id):

        profile = self.get_engineer(engineer_id)

        if not profile:
            return Response(
                {
                    "success": False,
                    "message": "Engineer not found.",
                    "data": None,
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        profile.is_active = False
        profile.user.is_active = False

        profile.save(update_fields=["is_active", "updated_at"])
        profile.user.save(update_fields=["is_active"])

        ControllerAssignment.objects.filter(
            engineer=profile.user,
            is_active=True,
        ).update(is_active=False)

        return Response(
            {
                "success": True,
                "message": "Engineer deactivated successfully.",
                "data": None,
            },
            status=status.HTTP_200_OK,
        )


# =========================================================
# CONTROLLER ASSIGNMENT LIST AND CREATE
# ADMIN ONLY
# =========================================================


class ControllerAssignmentListCreateAPIView(APIView):

    permission_classes = [IsAuthenticated, IsActiveProfile, IsAdminRole]

    def get(self, request):

        assignments = ControllerAssignment.objects.select_related(
            "engineer",
            "engineer__profile",
            "controller",
            "assigned_by",
        ).order_by("-assigned_at")

        engineer_id = request.query_params.get("engineer_id")
        controller_id = request.query_params.get("controller_id")
        is_active = request.query_params.get("is_active")

        if engineer_id:
            assignments = assignments.filter(engineer_id=engineer_id)

        if controller_id:
            assignments = assignments.filter(controller_id=controller_id)

        if is_active is not None:
            assignments = assignments.filter(is_active=is_active.lower() == "true")

        serializer = ControllerAssignmentSerializer(
            assignments,
            many=True,
        )

        return Response(
            {
                "success": True,
                "message": "Controller assignments retrieved successfully.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):

        serializer = ControllerAssignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        engineer = serializer.validated_data["engineer"]
        controller = serializer.validated_data["controller"]

        assignment, created = ControllerAssignment.objects.get_or_create(
            engineer=engineer,
            controller=controller,
            defaults={
                "assigned_by": request.user,
                "is_active": True,
            },
        )

        if not created:

            if assignment.is_active:
                return Response(
                    {
                        "success": False,
                        "message": "This controller is already assigned to this engineer.",
                        "data": None,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            assignment.is_active = True
            assignment.assigned_by = request.user
            assignment.save(update_fields=["is_active", "assigned_by"])

        return Response(
            {
                "success": True,
                "message": "Controller assigned successfully.",
                "data": ControllerAssignmentSerializer(assignment).data,
            },
            status=status.HTTP_201_CREATED,
        )


# =========================================================
# CONTROLLER ASSIGNMENT DEACTIVATE
# ADMIN ONLY
# =========================================================


class ControllerAssignmentDetailAPIView(APIView):

    permission_classes = [IsAuthenticated, IsActiveProfile, IsAdminRole]

    def delete(self, request, assignment_id):

        try:
            assignment = ControllerAssignment.objects.get(
                id=assignment_id,
                is_active=True,
            )
        except ControllerAssignment.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "Active controller assignment not found.",
                    "data": None,
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        assignment.is_active = False
        assignment.save(update_fields=["is_active"])

        return Response(
            {
                "success": True,
                "message": "Controller assignment removed successfully.",
                "data": None,
            },
            status=status.HTTP_200_OK,
        )


# =========================================================
# ENGINEER ACCESSIBLE CONTROLLERS
# ADMIN AND ENGINEER
# =========================================================


class MyControllersAPIView(APIView):

    permission_classes = [IsAuthenticated, IsActiveProfile]

    def get(self, request):

        controllers = get_accessible_controllers(request.user)

        data = [
            {
                "id": controller.id,
                "controller_id": controller.controller_id,
                "controller_name": controller.controller_name,
                "hardware_type": controller.hardware_type,
                "status": controller.status,
                "last_seen_at": controller.last_seen_at,
            }
            for controller in controllers
        ]

        return Response(
            {
                "success": True,
                "message": "Accessible controllers retrieved successfully.",
                "data": data,
            },
            status=status.HTTP_200_OK,
        )
