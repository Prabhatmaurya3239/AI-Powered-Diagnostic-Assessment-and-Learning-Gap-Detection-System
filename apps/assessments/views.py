from rest_framework import viewsets, status, views
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import AssessmentCampaign, CampaignParticipant
from .serializers import (
    AssessmentCampaignSerializer, AssessmentCampaignCreateUpdateSerializer,
    CampaignParticipantSerializer, CampaignEnrollSerializer
)
from core.permissions import IsTeacherOrAdmin, IsStudent


class AssessmentCampaignViewSet(viewsets.ModelViewSet):
    """ViewSet for managing assessment campaigns."""
    queryset = AssessmentCampaign.objects.all()
    serializer_class = AssessmentCampaignSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'subject']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'start_date', 'end_date']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'teacher':
            return AssessmentCampaign.objects.filter(created_by=user)
        elif user.role == 'admin':
            return AssessmentCampaign.objects.all()
        else:
            return AssessmentCampaign.objects.filter(participants__student=user)

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return AssessmentCampaignCreateUpdateSerializer
        return AssessmentCampaignSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated, IsTeacherOrAdmin()]
        return [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['get'])
    def participants(self, request, pk=None):
        """Get participants for a campaign."""
        campaign = self.get_object()
        participants = campaign.participants.all()
        serializer = CampaignParticipantSerializer(participants, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsStudent])
    def enroll(self, request, pk=None):
        """Enroll a student in a campaign using access code."""
        campaign = self.get_object()

        if CampaignParticipant.objects.filter(campaign=campaign, student=request.user).exists():
            return Response(
                {'error': 'You are already enrolled in this campaign.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not campaign.is_active_now():
            return Response(
                {'error': 'Campaign is not currently active.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        participant = CampaignParticipant.objects.create(
            campaign=campaign,
            student=request.user
        )

        return Response(
            CampaignParticipantSerializer(participant).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated, IsStudent])
    def join_by_code(self, request):
        """Join a campaign using access code."""
        serializer = CampaignEnrollSerializer(data=request.data)
        if serializer.is_valid():
            campaign = serializer.campaign

            participant, created = CampaignParticipant.objects.get_or_create(
                campaign=campaign,
                student=request.user
            )

            if not created:
                return Response(
                    {'error': 'You are already enrolled in this campaign.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            return Response(
                {'message': f'Successfully enrolled in {campaign.title}',
                 'campaign': AssessmentCampaignSerializer(campaign).data},
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CampaignParticipantViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing campaign participants."""
    queryset = CampaignParticipant.objects.all()
    serializer_class = CampaignParticipantSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['campaign', 'student']
    ordering_fields = ['joined_at', 'score']
    ordering = ['-score']
