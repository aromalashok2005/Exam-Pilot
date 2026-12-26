from rest_framework.permissions import BasePermission


class IsTutor(BasePermission):
    message = "Only tutors are allowed."
    # has_permission - request-level check before the view runs, blocks users whose role isn’t tutor from reaching tutor-only endpoints.

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request.user, "role", None) == "tutor"
        )

    # has_object_permission - resource-level check. It checks whether the tutor owns the specific object. DRF calls this automatically in generic detail views

    def has_object_permission(self, request, view, obj):
        if request.user != getattr(obj, "tutor", None):
            self.message = "Only the tutor who owns this resource is allowed."
            return False
        return True
# getattr(object, "attribute", default) reads an attribute by name and returns the default if the object doesn’t have that attribute.

class IsStudent(BasePermission):
    message = "Only a student is allowed."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request.user, "role", None) == "student"
        )

    