from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DiagnosticItemViewSet

router = DefaultRouter()
router.register(r'', DiagnosticItemViewSet, basename='item')

urlpatterns = [path('', include(router.urls))]
