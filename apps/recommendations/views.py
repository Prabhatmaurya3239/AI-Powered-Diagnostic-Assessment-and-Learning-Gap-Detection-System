from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

class LearningPathViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
