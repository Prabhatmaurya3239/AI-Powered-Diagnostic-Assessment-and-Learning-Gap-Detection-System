from django.urls import path
from .views import (
    LandingView, LoginView, RegisterView, ForgotPasswordView,
    TeacherDashboardView, AssessmentsListView, AssessmentCreateView,
    SkillGraphView, TeacherAnalyticsView, ReportView,
    StudentDashboardView, StudentAssessmentView, ResultAnalysisView,
    AIFeedbackView
)

app_name = 'frontend'

urlpatterns = [
    # Auth Pages
    path('', LandingView.as_view(), name='landing'),
    path('login/', LoginView.as_view(), name='login'),
    path('register/', RegisterView.as_view(), name='register'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot_password'),

    # Teacher Pages
    path('teacher/dashboard/', TeacherDashboardView.as_view(), name='teacher_dashboard'),
    path('teacher/assessments/', AssessmentsListView.as_view(), name='assessments_list'),
    path('teacher/assessments/create/', AssessmentCreateView.as_view(), name='assessment_create'),
    path('teacher/skill-graph/', SkillGraphView.as_view(), name='skill_graph'),
    path('teacher/analytics/', TeacherAnalyticsView.as_view(), name='teacher_analytics'),
    path('teacher/reports/<int:student_id>/', ReportView.as_view(), name='report_detail'),

    # Student Pages
    path('student/dashboard/', StudentDashboardView.as_view(), name='student_dashboard'),
    path('student/assessment/<int:id>/', StudentAssessmentView.as_view(), name='student_assessment'),
    path('student/results/<int:id>/', ResultAnalysisView.as_view(), name='result_analysis'),
    path('student/ai-feedback/<int:id>/', AIFeedbackView.as_view(), name='ai_feedback'),
]
