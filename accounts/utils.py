from accounts.models import ControllerAssignment


def is_admin(user):

    if not user or not user.is_authenticated or not user.is_active:
        return False

    try:
        return user.profile.is_active and user.profile.role == "ADMIN"
    except Exception:
        return False


def is_engineer(user):

    if not user or not user.is_authenticated or not user.is_active:
        return False

    try:
        return user.profile.is_active and user.profile.role == "ENGINEER"
    except Exception:
        return False


def get_assigned_controller_ids(user):

    return ControllerAssignment.objects.filter(
        engineer=user,
        is_active=True,
        controller__is_active=True,
    ).values_list("controller_id", flat=True)


def get_accessible_controllers(user):

    from monitoring.models import Controller

    if is_admin(user):
        return Controller.objects.filter(is_active=True)

    if is_engineer(user):
        return Controller.objects.filter(
            id__in=get_assigned_controller_ids(user),
            is_active=True,
        )

    return Controller.objects.none()


def has_controller_access(user, controller):

    if is_admin(user):
        return True

    if not is_engineer(user):
        return False

    return ControllerAssignment.objects.filter(
        engineer=user,
        controller=controller,
        is_active=True,
        controller__is_active=True,
    ).exists()
