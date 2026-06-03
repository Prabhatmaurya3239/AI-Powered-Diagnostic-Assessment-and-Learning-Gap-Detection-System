from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from skills.models import Skill, SkillRelationship, SkillCategory
from assessments.models import AssessmentCampaign, CampaignParticipant
from diagnostic_items.models import DiagnosticItem, MCQOption, DiagnosticItemSkill
from attempts.models import Attempt, AttemptResponse
from services.skill_graph_service import SkillGraphService

User = get_user_model()


class Command(BaseCommand):
    help = 'Load sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write("Loading sample data...")

        # Create users
        self.create_users()
        self.create_skills()
        self.create_campaign()
        self.create_questions()
        self.create_student_responses()

        self.stdout.write(self.style.SUCCESS("✓ Sample data loaded successfully!"))
        self.stdout.write("\nTest Credentials:")
        self.stdout.write("  Teacher: teacher1 / password123")
        self.stdout.write("  Student: student1 / password123")
        self.stdout.write("\nCampaign Access Code: MATH01")

    def create_users(self):
        self.stdout.write("Creating users...")

        # Create admin
        User.objects.filter(username='admin').delete()
        User.objects.create_superuser('admin', 'admin@test.com', 'admin123', role='admin')

        # Create teachers
        for i in range(1, 4):
            User.objects.filter(username=f'teacher{i}').delete()
            User.objects.create_user(
                username=f'teacher{i}',
                email=f'teacher{i}@test.com',
                password='password123',
                role='teacher',
                first_name=f'Teacher',
                last_name=f'{i}',
                school_name='Test School'
            )

        # Create students
        for i in range(1, 11):
            User.objects.filter(username=f'student{i}').delete()
            User.objects.create_user(
                username=f'student{i}',
                email=f'student{i}@test.com',
                password='password123',
                role='student',
                first_name=f'Student',
                last_name=f'{i}',
                grade_level='Grade 7'
            )

        self.stdout.write("  ✓ Created 1 admin, 3 teachers, 10 students")

    def create_skills(self):
        self.stdout.write("Creating skills...")

        teacher = User.objects.get(username='teacher1')

        skills_data = [
            ('Tables', 'Multiplication tables 1-12', 1, 'mathematics'),
            ('Multiplication', 'Basic multiplication concepts', 2, 'mathematics'),
            ('Division', 'Division operations', 2, 'mathematics'),
            ('Fractions', 'Understanding fractions', 3, 'mathematics'),
            ('Algebra', 'Basic algebraic equations', 4, 'mathematics'),
        ]

        skills_dict = {}
        for name, desc, difficulty, subject in skills_data:
            skill, _ = Skill.objects.get_or_create(
                name=name,
                defaults={
                    'description': desc,
                    'difficulty_level': difficulty,
                    'subject': subject,
                    'created_by': teacher,
                    'is_active': True
                }
            )
            skills_dict[name] = skill
            # Sync to Neo4j
            SkillGraphService.sync_skill_to_neo4j(skill)

        # Create relationships
        relationships = [
            ('Tables', 'Multiplication'),
            ('Multiplication', 'Division'),
            ('Multiplication', 'Fractions'),
            ('Division', 'Fractions'),
            ('Fractions', 'Algebra'),
        ]

        for prereq_name, dep_name in relationships:
            rel, created = SkillRelationship.objects.get_or_create(
                prerequisite_skill=skills_dict[prereq_name],
                dependent_skill=skills_dict[dep_name],
                defaults={'relationship_type': 'prerequisite'}
            )
            if created:
                SkillGraphService.sync_relationship_to_neo4j(rel)

        # Create category
        category, _ = SkillCategory.objects.get_or_create(
            name='Mathematics Fundamentals',
            defaults={
                'description': 'Core mathematics skills',
                'subject': 'mathematics'
            }
        )
        category.skills.set(skills_dict.values())

        self.stdout.write(f"  ✓ Created {len(skills_dict)} skills with relationships")
        return skills_dict

    def create_campaign(self):
        self.stdout.write("Creating campaign...")

        teacher = User.objects.get(username='teacher1')

        campaign, _ = AssessmentCampaign.objects.get_or_create(
            title='Grade 7 - Fractions Assessment',
            defaults={
                'description': 'Comprehensive assessment of fraction skills',
                'subject': 'mathematics',
                'created_by': teacher,
                'start_date': timezone.now(),
                'end_date': timezone.now() + timedelta(days=7),
                'duration_minutes': 60,
                'access_code': 'MATH01',
                'status': 'active',
                'max_participants': 50,
                'is_public': True
            }
        )

        # Enroll students
        students = User.objects.filter(role='student')
        for student in students:
            CampaignParticipant.objects.get_or_create(
                campaign=campaign,
                student=student
            )

        self.stdout.write(f"  ✓ Created campaign '{campaign.title}' with {students.count()} students")
        return campaign

    def create_questions(self):
        self.stdout.write("Creating diagnostic questions...")

        teacher = User.objects.get(username='teacher1')
        campaign = AssessmentCampaign.objects.get(title='Grade 7 - Fractions Assessment')
        skills = Skill.objects.all()

        questions = [
            {
                'text': 'What is 3 × 4?',
                'type': 'mcq',
                'difficulty': 1,
                'bloom': 'remember',
                'correct': '12',
                'options': ['8', '12', '15', '20'],
                'skill_ids': [1, 2]  # Tables, Multiplication
            },
            {
                'text': 'Calculate 3/4 × 2/5',
                'type': 'mcq',
                'difficulty': 3,
                'bloom': 'apply',
                'correct': '6/20',
                'options': ['6/9', '6/20', '5/9', '15/8'],
                'skill_ids': [2, 4]  # Multiplication, Fractions
            },
            {
                'text': 'Simplify 8/12',
                'type': 'short_answer',
                'difficulty': 2,
                'bloom': 'apply',
                'correct': '2/3',
                'skill_ids': [4]  # Fractions
            },
            {
                'text': 'If 5x = 20, what is x?',
                'type': 'numerical',
                'difficulty': 2,
                'bloom': 'apply',
                'correct': '4',
                'skill_ids': [5]  # Algebra
            },
            {
                'text': 'Convert 0.75 to a fraction',
                'type': 'mcq',
                'difficulty': 2,
                'bloom': 'understand',
                'correct': '3/4',
                'options': ['2/4', '3/4', '1/2', '4/5'],
                'skill_ids': [4]  # Fractions
            },
        ]

        for pos, q_data in enumerate(questions, 1):
            item, created = DiagnosticItem.objects.get_or_create(
                campaign=campaign,
                position=pos,
                question_text=q_data['text'],
                defaults={
                    'question_type': q_data['type'],
                    'difficulty_level': q_data['difficulty'],
                    'bloom_level': q_data['bloom'],
                    'correct_answer': q_data['correct'],
                    'created_by': teacher,
                    'is_active': True,
                    'points': 1
                }
            )

            if created and q_data['type'] == 'mcq':
                for opt_pos, opt_text in enumerate(q_data['options'], 1):
                    MCQOption.objects.create(
                        item=item,
                        option_text=opt_text,
                        is_correct=(opt_text == q_data['correct']),
                        position=opt_pos
                    )

            # Link skills
            for skill_id in q_data['skill_ids']:
                DiagnosticItemSkill.objects.get_or_create(
                    item=item,
                    skill_id=skill_id,
                    defaults={'proficiency_required': q_data['difficulty']}
                )

        self.stdout.write(f"  ✓ Created {len(questions)} diagnostic questions")

    def create_student_responses(self):
        self.stdout.write("Creating sample student responses...")

        campaign = AssessmentCampaign.objects.get(title='Grade 7 - Fractions Assessment')
        items = campaign.items.all()

        for participant in campaign.participants.all()[:3]:  # Create responses for first 3 students
            attempt, _ = Attempt.objects.get_or_create(
                campaign=campaign,
                student=participant.student,
                defaults={
                    'started_at': timezone.now(),
                    'completed_at': timezone.now() + timedelta(minutes=45),
                    'status': 'evaluated',
                    'total_score': 3,
                    'percentage': 60
                }
            )

            for item in items[:3]:  # Responses for first 3 questions
                responses = AttemptResponse.objects.filter(attempt=attempt, item=item)

                if not responses.exists():
                    if item.question_type == 'mcq':
                        correct_option = item.options.filter(is_correct=True).first()
                        AttemptResponse.objects.create(
                            attempt=attempt,
                            item=item,
                            response_mcq_option=correct_option,
                            is_correct=True,
                            confidence_score=85,
                            time_taken_seconds=120
                        )
                    elif item.question_type == 'numerical':
                        AttemptResponse.objects.create(
                            attempt=attempt,
                            item=item,
                            response_text='4',
                            is_correct=True,
                            confidence_score=75,
                            time_taken_seconds=90
                        )
                    else:
                        AttemptResponse.objects.create(
                            attempt=attempt,
                            item=item,
                            response_text='2/3',
                            is_correct=True,
                            confidence_score=70,
                            time_taken_seconds=100
                        )

        self.stdout.write("  ✓ Created sample responses for 3 students")
