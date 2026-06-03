from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Attempt, AttemptResponse
from .serializers import AttemptSerializer, AttemptResponseSerializer
from core.permissions import IsStudent

class AttemptViewSet(viewsets.ModelViewSet):
    queryset = Attempt.objects.all()
    serializer_class = AttemptSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['campaign', 'student', 'status']
    ordering_fields = ['started_at', 'percentage']
    ordering = ['-started_at']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'student':
            return Attempt.objects.filter(student=user)
        elif user.role == 'teacher':
            return Attempt.objects.filter(campaign__created_by=user)
        return Attempt.objects.all()

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def submit_response(self, request, pk=None):
        attempt = self.get_object()
        if attempt.status != 'in_progress':
            return Response({'error': 'Attempt is not in progress'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = AttemptResponseSerializer(data=request.data)
        if serializer.is_valid():
            response = serializer.save(attempt=attempt)
            return Response(AttemptResponseSerializer(response).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def submit_attempt(self, request, pk=None):
        attempt = self.get_object()
        attempt.status = 'submitted'
        attempt.save()
        return Response({'message': 'Attempt submitted successfully'}, status=status.HTTP_200_OK)
