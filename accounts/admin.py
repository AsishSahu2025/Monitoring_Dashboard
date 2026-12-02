from django.contrib import admin
from accounts.models import UserProfile, ControllerAssignment


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "user",
        "role",
        "phone_number",
        "designation",
        "is_active",
        "created_at",
    )

    list_filter = (
        "role",
        "is_active",
    )

    search_fields = (
        "user__username",
        "user__email",
        "phone_number",
    )


@admin.register(ControllerAssignment)
class ControllerAssignmentAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "engineer",
        "controller",
        "assigned_by",
        "assigned_at",
        "is_active",
    )

    list_filter = (
        "is_active",
        "assigned_at",
    )

    search_fields = (
        "engineer__username",
        "controller__controller_id",
    )
