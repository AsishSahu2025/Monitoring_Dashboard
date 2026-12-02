from django.urls import path

from accounts.views import (
    LoginAPIView,
    LogoutAPIView,
    RefreshTokenAPIView,
    MyProfileAPIView,
    ChangePasswordAPIView,
    EngineerListCreateAPIView,
    EngineerDetailAPIView,
    ControllerAssignmentListCreateAPIView,
    ControllerAssignmentDetailAPIView,
    MyControllersAPIView,
)

urlpatterns = [
    path("login/", LoginAPIView.as_view(), name="login"),
    path("logout/", LogoutAPIView.as_view(), name="logout"),
    path("token/refresh/", RefreshTokenAPIView.as_view(), name="token-refresh"),
    path("profile/", MyProfileAPIView.as_view(), name="my-profile"),
    path("change-password/", ChangePasswordAPIView.as_view(), name="change-password"),
    path("engineers/", EngineerListCreateAPIView.as_view(), name="engineer-list-create"),
    path("engineers/<int:engineer_id>/", EngineerDetailAPIView.as_view(), name="engineer-detail"),
    path("assignments/", ControllerAssignmentListCreateAPIView.as_view(), name="assignment-list-create"),
    path("assignments/<int:assignment_id>/", ControllerAssignmentDetailAPIView.as_view(), name="assignment-detail"),
    path("my-controllers/", MyControllersAPIView.as_view(), name="my-controllers"),
]
