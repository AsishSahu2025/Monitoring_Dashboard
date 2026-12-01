from django.contrib import admin

from monitoring.models import Controller, ControllerPin

# =====================================================
# CONTROLLER PIN INLINE
# =====================================================


class ControllerPinInline(admin.TabularInline):

    model = ControllerPin
    extra = 1
    fields = (
        "gpio_number",
        "pin_name",
        "function",
        "configuration_status",
        "monitoring_enabled",
    )
    show_change_link = True


# =====================================================
# CONTROLLER ADMIN
# =====================================================


@admin.register(Controller)
class ControllerAdmin(admin.ModelAdmin):

    list_display = (
        "controller_id",
        "controller_name",
        "hardware_type",
        "status",
        "last_seen_at",
        "is_active",
        "created_at",
    )

    list_filter = (
        "status",
        "hardware_type",
        "is_active",
        "created_at",
    )

    search_fields = (
        "controller_id",
        "controller_name",
        "hardware_type",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "last_seen_at",
    )

    ordering = ("-created_at",)

    list_per_page = 25

    inlines = [ControllerPinInline]


# =====================================================
# CONTROLLER PIN ADMIN
# =====================================================


@admin.register(ControllerPin)
class ControllerPinAdmin(admin.ModelAdmin):

    list_display = (
        "controller",
        "gpio_number",
        "pin_name",
        "function",
        "configuration_status",
        "monitoring_enabled",
        "created_at",
    )

    list_filter = (
        "configuration_status",
        "monitoring_enabled",
        "controller",
        "created_at",
    )

    search_fields = (
        "controller__controller_id",
        "controller__controller_name",
        "gpio_number",
        "pin_name",
        "function",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("controller", "gpio_number")

    list_editable = (
        "configuration_status",
        "monitoring_enabled",
    )

    list_per_page = 25
