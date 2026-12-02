from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.models import (
    UserProfile,
    ControllerAssignment,
)

User = get_user_model()


class LoginSerializer(serializers.Serializer):

    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class UserProfileSerializer(serializers.ModelSerializer):

    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "phone_number",
            "designation",
            "is_active",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "role",
            "is_active",
            "created_at",
        ]


class EngineerCreateSerializer(serializers.Serializer):

    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    phone_number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    designation = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate_username(self, value):

        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Username already exists.")

        return value

    def validate_email(self, value):

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email already exists.")

        return value


class EngineerUpdateSerializer(serializers.Serializer):

    email = serializers.EmailField(required=False)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    phone_number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    designation = serializers.CharField(max_length=100, required=False, allow_blank=True)
    is_active = serializers.BooleanField(required=False)

    def validate_email(self, value):

        user = self.context["engineer"]

        if User.objects.filter(email__iexact=value).exclude(pk=user.pk).exists():

            raise serializers.ValidationError("Email already belongs to another user.")

        return value


class ControllerAssignmentSerializer(serializers.ModelSerializer):

    engineer_username = serializers.CharField(source="engineer.username", read_only=True)
    controller_code = serializers.CharField(source="controller.controller_id", read_only=True)

    class Meta:
        model = ControllerAssignment
        fields = [
            "id",
            "engineer",
            "engineer_username",
            "controller",
            "controller_code",
            "assigned_by",
            "assigned_at",
            "is_active",
        ]

        read_only_fields = [
            "id",
            "assigned_by",
            "assigned_at",
        ]

    def validate(self, attrs):

        engineer = attrs["engineer"]
        controller = attrs["controller"]

        if not hasattr(engineer, "profile"):
            raise serializers.ValidationError(
                {"engineer": "User does not have a profile."}
            )

        if (
            engineer.profile.role != UserProfile.Role.ENGINEER
            or not engineer.profile.is_active
            or not engineer.is_active
        ):
            raise serializers.ValidationError(
                {"engineer": "Select an active Engineer account."}
            )

        if not controller.is_active:
            raise serializers.ValidationError(
                {"controller": "Cannot assign an inactive controller."}
            )

        return attrs


class ChangePasswordSerializer(serializers.Serializer):

    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):

        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )

        return attrs
