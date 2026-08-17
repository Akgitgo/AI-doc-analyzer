from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsManagerOrAbove(BasePermission):
    """Allows write access only to managers/admins; read access to any authenticated user."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_manager_or_above
        )


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)


class IsOwnerOrManager(BasePermission):
    """Object-level permission: owner of the resource, or a manager/admin."""

    def has_object_permission(self, request, view, obj):
        owner = getattr(obj, "owner", None) or getattr(obj, "uploaded_by", None)
        if request.user.is_manager_or_above:
            return True
        return owner == request.user
