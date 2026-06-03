from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Allow access only to admin users."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'


class IsTeacher(permissions.BasePermission):
    """Allow access only to teacher users."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'teacher'


class IsStudent(permissions.BasePermission):
    """Allow access only to student users."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'student'


class IsTeacherOrAdmin(permissions.BasePermission):
    """Allow access only to teacher or admin users."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in ['teacher', 'admin']


class IsOwnUserOrAdmin(permissions.BasePermission):
    """Allow access only to own user profile or admin."""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        return obj.id == request.user.id


class IsTeacherOfCampaign(permissions.BasePermission):
    """Allow access only to the teacher who created the campaign."""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        return obj.created_by_id == request.user.id


class IsStudentOrTeacherInCampaign(permissions.BasePermission):
    """Allow access to students/teachers in the campaign."""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        if request.user.role == 'teacher':
            return obj.created_by_id == request.user.id
        if request.user.role == 'student':
            return obj.campaign.campaign_participants.filter(student_id=request.user.id).exists()
        return False
