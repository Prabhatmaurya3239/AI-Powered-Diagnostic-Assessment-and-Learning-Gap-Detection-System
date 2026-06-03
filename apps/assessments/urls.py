from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AssessmentCampaignViewSet, CampaignParticipantViewSet

router = DefaultRouter()
router.register(r'campaigns', AssessmentCampaignViewSet, basename='campaign')
router.register(r'participants', CampaignParticipantViewSet, basename='participant')

urlpatterns = [
    path('', include(router.urls)),
]
