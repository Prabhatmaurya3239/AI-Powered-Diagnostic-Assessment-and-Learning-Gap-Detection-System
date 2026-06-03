from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SkillViewSet, SkillRelationshipViewSet, SkillCategoryViewSet, LearningPathView
)

router = DefaultRouter()
router.register(r'', SkillViewSet, basename='skill')
router.register(r'relationships', SkillRelationshipViewSet, basename='skill-relationship')
router.register(r'categories', SkillCategoryViewSet, basename='skill-category')

urlpatterns = [
    path('path/', LearningPathView.as_view(), name='learning-path'),
    path('', include(router.urls)),
]
