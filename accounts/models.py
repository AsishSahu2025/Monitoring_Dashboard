from django.conf import settings
from django.db import models


class UserProfile(models.Model):

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        ENGINEER = "ENGINEER", "Engineer"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ENGINEER, db_index=True)
    phone_number = models.CharField(max_length=20, blank=True)
    designation = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "accounts_user_profile"

    def __str__(self):
        return f"{self.user.username} - {self.role}"


class ControllerAssignment(models.Model):

    engineer = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="controller_assignments",)
    controller = models.ForeignKey("monitoring.Controller",on_delete=models.CASCADE,related_name="engineer_assignments",)
    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,related_name="controller_assignments_created",)
    assigned_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "accounts_controller_assignment"
        constraints = [
            models.UniqueConstraint(
                fields=["engineer", "controller"],
                name="unique_engineer_controller_assignment",
            )
        ]

    def __str__(self):
        return f"{self.engineer.username} - " f"{self.controller.controller_id}"
