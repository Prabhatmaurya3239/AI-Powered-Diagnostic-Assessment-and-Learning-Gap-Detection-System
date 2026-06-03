from django.shortcuts import render, redirect
from django.views.generic import TemplateView

class LandingView(TemplateView):
    template_name = 'landing.html'

class LoginView(TemplateView):
    template_name = 'accounts/login.html'

class RegisterView(TemplateView):
    template_name = 'accounts/register.html'

class ForgotPasswordView(TemplateView):
    template_name = 'accounts/forgot_password.html'

class TeacherDashboardView(TemplateView):
    template_name = 'teacher/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'total_students': 148,
            'active_assessments': 4,
            'learning_gaps_detected': 32,
            'average_class_mastery': 74.5,
            'recent_activities': [
                {'time': '5 mins ago', 'text': 'Student Alex Mercer completed "Diagnostic Assessment on Fractions" with 85% mastery.', 'type': 'completion'},
                {'time': '20 mins ago', 'text': 'New learning gap "Weak Multiplication Foundation" detected in 12 students.', 'type': 'gap'},
                {'time': '1 hour ago', 'text': 'Teacher created a new Assessment: "Linear Equations diagnostic".', 'type': 'creation'},
                {'time': '2 hours ago', 'text': 'AI recommendation engine generated study plans for 18 struggling students.', 'type': 'ai'},
            ]
        })
        return context

class AssessmentsListView(TemplateView):
    template_name = 'teacher/assessments_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['assessments'] = [
            {
                'id': 1,
                'name': 'Algebra & Fractions Diagnostic',
                'duration': '45 mins',
                'students_joined': 42,
                'status': 'Active',
                'status_class': 'success',
                'created_at': 'June 1, 2026'
            },
            {
                'id': 2,
                'name': 'Basic Mathematics Foundation Assessment',
                'duration': '30 mins',
                'students_joined': 120,
                'status': 'Completed',
                'status_class': 'secondary',
                'created_at': 'May 15, 2026'
            },
            {
                'id': 3,
                'name': 'Multiplication & Tables Diagnostic',
                'duration': '20 mins',
                'students_joined': 85,
                'status': 'Active',
                'status_class': 'success',
                'created_at': 'June 2, 2026'
            },
            {
                'id': 4,
                'name': 'Linear & Quadratic Equations pre-test',
                'duration': '50 mins',
                'students_joined': 0,
                'status': 'Draft',
                'status_class': 'warning',
                'created_at': 'June 3, 2026'
            }
        ]
        return context

class AssessmentCreateView(TemplateView):
    template_name = 'teacher/assessment_create.html'

class SkillGraphView(TemplateView):
    template_name = 'teacher/skill_graph.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Skills list for autocomplete/modals
        context['skills'] = [
            {'id': 'tables', 'name': 'Times Tables', 'subject': 'Math', 'level': 'Basic'},
            {'id': 'mult', 'name': 'Multiplication', 'subject': 'Math', 'level': 'Basic'},
            {'id': 'frac', 'name': 'Fractions', 'subject': 'Math', 'level': 'Intermediate'},
            {'id': 'alg', 'name': 'Algebra', 'subject': 'Math', 'level': 'Advanced'}
        ]
        return context

class TeacherAnalyticsView(TemplateView):
    template_name = 'teacher/analytics.html'

class ReportView(TemplateView):
    template_name = 'teacher/report.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'student': {
                'name': 'Alex Mercer',
                'id': 'STD-2026-983',
                'grade': '8th Grade',
                'class': 'Mathematics - Sec A',
                'last_assessed': 'June 03, 2026'
            },
            'summary': {
                'overall_score': '68/100',
                'mastery_level': 'Developing',
                'mastery_percentage': 68,
                'test_duration': '34 minutes',
                'rank_in_class': '24th of 35'
            },
            'skills': [
                {'name': 'Tables & Division Basics', 'status': 'Mastered', 'status_class': 'success', 'score': 95},
                {'name': 'Multiplication Concepts', 'status': 'Mastered', 'status_class': 'success', 'score': 88},
                {'name': 'Fraction Simplification', 'status': 'Developing', 'status_class': 'warning', 'score': 60},
                {'name': 'Algebra Foundations', 'status': 'Critical Gap', 'status_class': 'danger', 'score': 32}
            ],
            'gaps': [
                {'concept': 'Algebra Foundations', 'root_cause': 'Struggles with fraction division prerequisites. The student cannot isolate variables in algebra because of conceptual difficulties with common denominators during equation steps.', 'priority': 'High'},
                {'concept': 'Fraction Simplification', 'root_cause': 'Lack of automaticity in finding the Greatest Common Divisor (GCD) for larger values.', 'priority': 'Medium'}
            ],
            'recommendations': [
                {'action': 'Targeted practice on Fraction Division concepts using visual block models.', 'resources': 'Khan Academy: Dividing Fractions (3 videos, 2 exercises)'},
                {'action': 'Participate in the 10-minute daily GCD flash exercises.', 'resources': 'Daily Platform Drills: Basic Division'},
                {'action': 'One-on-one session with teacher to review algebraic equations using visual scaling balance method.', 'resources': 'Classroom Office Hours'}
            ]
        })
        return context

class StudentDashboardView(TemplateView):
    template_name = 'student/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'student_name': 'Alex Mercer',
            'mastery_score': 72,
            'strong_skills_count': 5,
            'weak_skills_count': 2,
            'pending_assessments_count': 1,
            'pending_assessments': [
                {'id': 1, 'name': 'Linear Equations Diagnostic', 'due_date': 'Tomorrow, 5:00 PM', 'duration': '40 mins'}
            ],
            'journey_steps': [
                {'id': 1, 'name': 'Times Tables', 'status': 'Completed', 'status_class': 'success', 'icon': 'check-circle-fill', 'desc': 'Mastered multiplication tables 1-12'},
                {'id': 2, 'name': 'Multiplication & Division', 'status': 'Completed', 'status_class': 'success', 'icon': 'check-circle-fill', 'desc': 'Comfortable with double-digit multiplication'},
                {'id': 3, 'name': 'Fractions & Ratios', 'status': 'Needs Improvement', 'status_class': 'warning', 'icon': 'exclamation-circle-fill', 'desc': 'Difficulty simplifying fractions and dividing ratios'},
                {'id': 4, 'name': 'Algebra Basics', 'status': 'Locked', 'status_class': 'secondary', 'icon': 'lock-fill', 'desc': 'Unlocks after mastering Fractions'}
            ]
        })
        return context

class StudentAssessmentView(TemplateView):
    template_name = 'student/assessment.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'assessment_title': 'Fractions and Ratio Foundations',
            'questions': [
                {
                    'id': 1,
                    'type': 'MCQ',
                    'question_text': 'What is the value of 3/4 divided by 2/3?',
                    'options': [
                        {'value': 'A', 'text': '9/8'},
                        {'value': 'B', 'text': '1/2'},
                        {'value': 'C', 'text': '5/7'},
                        {'value': 'D', 'text': '6/12'}
                    ]
                },
                {
                    'id': 2,
                    'type': 'Numerical',
                    'question_text': 'Simplify the fraction 24/36 to its simplest form. Write your answer in the form A/B (e.g. 1/2).'
                },
                {
                    'id': 3,
                    'type': 'ShortAnswer',
                    'question_text': 'Explain in your own words how you find the common denominator of two fractions (such as 1/6 and 3/8) before adding them.'
                }
            ]
        })
        return context

class ResultAnalysisView(TemplateView):
    template_name = 'student/result_analysis.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'score': 68,
            'correct_count': 12,
            'incorrect_count': 6,
            'strong_skills': ['Tables & Division Basics', 'Multiplication Concepts'],
            'weak_skills': ['Fraction Simplification', 'Algebra Foundations'],
            'root_cause': {
                'title': 'Weak Fraction Division Foundation',
                'description': 'The AI engine identified that your errors in basic Algebra stem from a failure to divide fractions correctly when rearranging variables. The core issue lies in fraction division (multiplying by the reciprocal), not the algebraic concept of isolating terms.'
            }
        })
        return context

class AIFeedbackView(TemplateView):
    template_name = 'student/ai_feedback.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'summary': 'Your overall math foundations are strong in whole-number operations, but your understanding of fractions requires structural correction. You struggle with reciprocal relationships in division, which creates secondary gaps in introductory algebra.',
            'gaps': [
                {'skill': 'Fraction Division', 'gap_desc': 'Confusing numerator/denominator inversion during multi-step division equations.'},
                {'skill': 'Greatest Common Divisor', 'gap_desc': 'Relying on brute force listing of divisors, which slows down fraction simplification.'}
            ],
            'path_steps': [
                {'index': 1, 'name': 'Visualizing Fractions', 'type': 'Video & Practice', 'duration': '15 mins', 'status': 'Recommended'},
                {'index': 2, 'name': 'The Reciprocal Method for Division', 'type': 'Interactive Exercise', 'duration': '10 mins', 'status': 'Up Next'},
                {'index': 3, 'name': 'Solving Algebraic Equations with Fractions', 'type': 'Skill Challenge', 'duration': '20 mins', 'status': 'Locked'}
            ],
            'suggestions': [
                'Try drawing pie charts or bar strips for division problems to visualize why division of a fraction smaller than 1 yields a larger number.',
                'Practice multiplying the reciprocal directly rather than attempting mental shortcut calculations.'
            ]
        })
        return context
