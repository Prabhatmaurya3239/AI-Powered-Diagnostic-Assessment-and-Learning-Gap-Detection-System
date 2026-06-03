from django.test import TestCase
from django.urls import reverse

class FrontendViewsTests(TestCase):
    """Test suite verifying that all frontend views compile and render correctly."""

    def test_landing_page(self):
        response = self.client.get(reverse('frontend:landing'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'landing.html')

    def test_login_page(self):
        response = self.client.get(reverse('frontend:login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')

    def test_register_page(self):
        response = self.client.get(reverse('frontend:register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/register.html')

    def test_forgot_password_page(self):
        response = self.client.get(reverse('frontend:forgot_password'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/forgot_password.html')

    def test_teacher_dashboard_page(self):
        response = self.client.get(reverse('frontend:teacher_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'teacher/dashboard.html')

    def test_assessments_list_page(self):
        response = self.client.get(reverse('frontend:assessments_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'teacher/assessments_list.html')

    def test_assessment_create_page(self):
        response = self.client.get(reverse('frontend:assessment_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'teacher/assessment_create.html')

    def test_skill_graph_page(self):
        response = self.client.get(reverse('frontend:skill_graph'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'teacher/skill_graph.html')

    def test_teacher_analytics_page(self):
        response = self.client.get(reverse('frontend:teacher_analytics'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'teacher/analytics.html')

    def test_report_detail_page(self):
        response = self.client.get(reverse('frontend:report_detail', args=[1]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'teacher/report.html')

    def test_student_dashboard_page(self):
        response = self.client.get(reverse('frontend:student_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'student/dashboard.html')

    def test_student_assessment_page(self):
        response = self.client.get(reverse('frontend:student_assessment', args=[1]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'student/assessment.html')

    def test_result_analysis_page(self):
        response = self.client.get(reverse('frontend:result_analysis', args=[1]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'student/result_analysis.html')

    def test_ai_feedback_page(self):
        response = self.client.get(reverse('frontend:ai_feedback', args=[1]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'student/ai_feedback.html')
