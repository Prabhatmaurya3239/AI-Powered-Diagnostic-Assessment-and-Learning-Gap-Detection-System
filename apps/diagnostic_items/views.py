from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import DiagnosticItem, MCQOption, DiagnosticItemSkill
from .serializers import DiagnosticItemSerializer, DiagnosticItemCreateUpdateSerializer
from core.permissions import IsTeacherOrAdmin


class DiagnosticItemViewSet(viewsets.ModelViewSet):
    queryset = DiagnosticItem.objects.filter(is_active=True)
    serializer_class = DiagnosticItemSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['campaign', 'question_type', 'difficulty_level', 'bloom_level']
    ordering_fields = ['position', 'difficulty_level', 'created_at']
    ordering = ['position']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return DiagnosticItemCreateUpdateSerializer
        return DiagnosticItemSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated, IsTeacherOrAdmin()]
        return [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save()

        if 'options_data' in request.data:
            for opt_data in request.data['options_data']:
                MCQOption.objects.create(item=item, **opt_data)

        if 'skills_data' in request.data:
            for skill_data in request.data['skills_data']:
                DiagnosticItemSkill.objects.create(item=item, **skill_data)

        return Response(DiagnosticItemSerializer(item).data, status=status.HTTP_201_CREATED)
