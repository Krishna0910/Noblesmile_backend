from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminDoctorOrPatientOwner(BasePermission):
    def has_permission(self, request, view) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user

        if user.is_staff or user.role in {"ADMIN", "DOCTOR"}:
            return True

        if user.role == "PATIENT" and obj.user_id == user.id:
            return request.method in SAFE_METHODS or view.action in {"partial_update", "update"}

        return False
