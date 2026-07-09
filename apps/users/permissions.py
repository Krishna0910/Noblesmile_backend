from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminOrSelf(BasePermission):
    def has_permission(self, request, view) -> bool:
        if view.action == "create":
            return request.user and request.user.is_staff
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj) -> bool:
        if request.user.is_staff:
            return True

        if request.method in SAFE_METHODS:
            return obj.pk == request.user.pk

        return obj.pk == request.user.pk and view.action in {"partial_update", "change_password"}


class IsAdminUserOrReadOwnUser(BasePermission):
    def has_permission(self, request, view) -> bool:
        return bool(request.user and request.user.is_authenticated)
