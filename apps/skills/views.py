from rest_framework import viewsets, status, views
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Skill, SkillRelationship, SkillCategory
from .serializers import (
    SkillSerializer, SkillCreateUpdateSerializer, SkillRelationshipSerializer,
    SkillCategorySerializer, SkillGraphStatisticsSerializer, LearningPathSerializer
)
from core.permissions import IsTeacher, IsTeacherOrAdmin
from services.skill_graph_service import SkillGraphService


class SkillViewSet(viewsets.ModelViewSet):
    """ViewSet for managing skills."""
    queryset = Skill.objects.filter(is_active=True)
    serializer_class = SkillSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['subject', 'difficulty_level']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'difficulty_level', 'created_at']
    ordering = ['subject', 'name']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return SkillCreateUpdateSerializer
        return SkillSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated, IsTeacherOrAdmin()]
        return [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get skill graph statistics."""
        stats = SkillGraphService.get_graph_statistics()
        if Skill.objects.exists():
            avg_difficulty = Skill.objects.filter(is_active=True).values_list('difficulty_level', flat=True)
            stats['average_difficulty'] = sum(avg_difficulty) / len(avg_difficulty) if avg_difficulty else 0
        else:
            stats['average_difficulty'] = 0

        serializer = SkillGraphStatisticsSerializer(stats)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def prerequisites(self, request, pk=None):
        """Get prerequisites for a specific skill."""
        skill = self.get_object()
        prerequisites = SkillGraphService.get_skill_prerequisites(skill.id)

        if prerequisites:
            skill_ids = [p['id'] for p in prerequisites]
            skills = Skill.objects.filter(id__in=skill_ids)
            serializer = SkillSerializer(skills, many=True)
            return Response({'prerequisites': serializer.data})

        return Response({'prerequisites': []})

    @action(detail=True, methods=['get'])
    def dependents(self, request, pk=None):
        """Get skills that depend on this skill."""
        skill = self.get_object()
        dependents = SkillGraphService.get_skill_dependents(skill.id)

        if dependents:
            skill_ids = [d['id'] for d in dependents]
            skills = Skill.objects.filter(id__in=skill_ids)
            serializer = SkillSerializer(skills, many=True)
            return Response({'dependents': serializer.data})

        return Response({'dependents': []})


class SkillRelationshipViewSet(viewsets.ModelViewSet):
    """ViewSet for managing skill relationships."""
    queryset = SkillRelationship.objects.all()
    serializer_class = SkillRelationshipSerializer
    permission_classes = [IsAuthenticated, IsTeacherOrAdmin]
    filterset_fields = ['prerequisite_skill', 'dependent_skill', 'relationship_type']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def destroy(self, request, *args, **kwargs):
        """Delete a relationship and sync with Neo4j."""
        instance = self.get_object()
        prerequisite_id = instance.prerequisite_skill_id
        dependent_id = instance.dependent_skill_id

        self.perform_destroy(instance)
        SkillGraphService.remove_relationship_from_neo4j(prerequisite_id, dependent_id)

        return Response(status=status.HTTP_204_NO_CONTENT)


class SkillCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for managing skill categories."""
    queryset = SkillCategory.objects.all()
    serializer_class = SkillCategorySerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['subject']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['subject', 'name']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated, IsTeacherOrAdmin()]
        return [IsAuthenticated]


class LearningPathView(views.APIView):
    """Find learning path between two skills."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LearningPathSerializer(data=request.data)
        if serializer.is_valid():
            start_skill_id = serializer.validated_data['start_skill_id']
            end_skill_id = serializer.validated_data['end_skill_id']

            path = SkillGraphService.find_learning_path(start_skill_id, end_skill_id)

            return Response({
                'start_skill_id': start_skill_id,
                'end_skill_id': end_skill_id,
                'path': path,
                'path_length': len(path) if path else 0
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
