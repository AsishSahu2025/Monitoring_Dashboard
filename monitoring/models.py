from django.db import models


class Controller(models.Model):

    class Status(models.TextChoices):
        ONLINE = "ONLINE", "Online"
        OFFLINE = "OFFLINE", "Offline"

    controller_id = models.CharField(max_length=100,unique=True,db_index=True)
    controller_name = models.CharField(max_length=150)
    hardware_type = models.CharField(max_length=50,default="ESP32-S2")
    status = models.CharField(max_length=20,choices=Status.choices,default=Status.OFFLINE)
    last_seen_at = models.DateTimeField(null=True,blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.controller_id} - {self.controller_name}"

    class Meta:
        db_table = "monitoring_controller"
        ordering = ["-created_at"]



class ControllerPin(models.Model):

    class PinStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        RESERVED = "RESERVED", "Reserved"
        UNUSED = "UNUSED", "Unused"

    controller = models.ForeignKey(Controller,on_delete=models.CASCADE,related_name="pins")
    gpio_number = models.CharField(max_length=30)
    pin_name = models.CharField(max_length=100)
    function = models.CharField(max_length=150,blank=True)
    configuration_status = models.CharField(max_length=20,choices=PinStatus.choices,default=PinStatus.UNUSED)
    monitoring_enabled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.controller.controller_id} - {self.gpio_number}"

    class Meta:
        db_table = "monitoring_controller_pin"

        constraints = [
            models.UniqueConstraint(
                fields=["controller", "gpio_number"],
                name="unique_controller_gpio_pin"
            )
        ]

        ordering = ["controller", "gpio_number"]