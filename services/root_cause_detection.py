import logging
from django.db.models import Q, Count, Avg
from attempts.models import Attempt, AttemptResponse
from diagnostic_items.models import DiagnosticItemSkill
from skills.models import Skill, SkillRelationship
from services.skill_graph_service import SkillGraphService

logger = logging.getLogger(__name__)


class RootCauseDetectionService:
    """Service for analyzing student performance and detecting root causes of learning gaps."""

    @staticmethod
    def analyze_student_performance(student_id, campaign_id):
        """
        Analyze a student's performance and identify weak skills and root causes.
        Returns:
        - skill_mastery: Dict of skill_id to mastery percentage
        - weak_skills: List of skill IDs with < 60% mastery
        - root_causes: Dict mapping weak skill to prerequisite failures
        """
        try:
            attempt = Attempt.objects.get(campaign_id=campaign_id, student_id=student_id)
        except Attempt.DoesNotExist:
            return {'skill_mastery': {}, 'weak_skills': [], 'root_causes': {}}

        skill_mastery = RootCauseDetectionService.identify_skill_mastery(student_id, campaign_id)
        weak_skills = [skill_id for skill_id, mastery in skill_mastery.items() if mastery < 60]

        root_causes = {}
        for weak_skill_id in weak_skills:
            root_cause = RootCauseDetectionService.detect_prerequisite_failures(weak_skill_id, skill_mastery)
            if root_cause:
                root_causes[weak_skill_id] = root_cause

        return {
            'skill_mastery': skill_mastery,
            'weak_skills': weak_skills,
            'root_causes': root_causes,
        }

    @staticmethod
    def identify_skill_mastery(student_id, campaign_id):
        """
        Calculate mastery percentage for each skill.
        Formula: (correct_responses / total_responses) * 100
        """
        # Get all responses from this student in this campaign
        responses = AttemptResponse.objects.filter(
            attempt__campaign_id=campaign_id,
            attempt__student_id=student_id,
            is_correct__isnull=False
        )

        skill_stats = {}

        for response in responses:
            item = response.item
            item_skills = item.skills.all()

            for item_skill in item_skills:
                skill_id = item_skill.skill_id
                if skill_id not in skill_stats:
                    skill_stats[skill_id] = {'correct': 0, 'total': 0}

                skill_stats[skill_id]['total'] += 1
                if response.is_correct:
                    skill_stats[skill_id]['correct'] += 1

        # Convert to percentages
        skill_mastery = {}
        for skill_id, stats in skill_stats.items():
            if stats['total'] > 0:
                mastery = (stats['correct'] / stats['total']) * 100
                skill_mastery[skill_id] = round(mastery, 2)

        return skill_mastery

    @staticmethod
    def detect_prerequisite_failures(skill_id, skill_mastery):
        """
        Find prerequisite skills that may be causing failures in the target skill.
        Returns the weakest prerequisite skill.
        """
        try:
            skill = Skill.objects.get(id=skill_id)
        except Skill.DoesNotExist:
            return None

        # Get prerequisites from Neo4j
        prerequisites = SkillGraphService.get_skill_prerequisites(skill_id)

        if not prerequisites:
            return None

        # Find the prerequisite with lowest mastery
        weakest_prereq = None
        lowest_mastery = 100

        for prereq in prerequisites:
            prereq_id = prereq['id']
            mastery = skill_mastery.get(prereq_id, 100)

            if mastery < lowest_mastery:
                lowest_mastery = mastery
                weakest_prereq = prereq_id

        # Only return if mastery is below threshold
        if weakest_prereq and lowest_mastery < 70:
            return {
                'skill_id': weakest_prereq,
                'mastery': lowest_mastery,
                'reason': f'Weak foundation in prerequisite skill'
            }

        return None

    @staticmethod
    def get_class_skill_analysis(campaign_id):
        """
        Get aggregate skill performance for the entire class.
        Returns skills sorted by weakness.
        """
        attempts = Attempt.objects.filter(campaign_id=campaign_id)
        if not attempts.exists():
            return []

        skill_performance = {}

        for attempt in attempts:
            responses = attempt.responses.all()
            for response in responses:
                item = response.item
                item_skills = item.skills.all()

                for item_skill in item_skills:
                    skill_id = item_skill.skill_id
                    if skill_id not in skill_performance:
                        skill_performance[skill_id] = {
                            'correct': 0,
                            'total': 0,
                            'affected_students': set()
                        }

                    skill_performance[skill_id]['total'] += 1
                    if response.is_correct:
                        skill_performance[skill_id]['correct'] += 1
                    else:
                        skill_performance[skill_id]['affected_students'].add(attempt.student_id)

        # Convert to percentages and sort by weakness
        result = []
        for skill_id, stats in skill_performance.items():
            if stats['total'] > 0:
                mastery = (stats['correct'] / stats['total']) * 100
                result.append({
                    'skill_id': skill_id,
                    'mastery': round(mastery, 2),
                    'affected_students': len(stats['affected_students']),
                    'total_attempts': stats['total']
                })

        return sorted(result, key=lambda x: x['mastery'])

    @staticmethod
    def get_student_learning_gaps(student_id, campaign_id):
        """
        Generate a comprehensive learning gaps report for a student.
        """
        analysis = RootCauseDetectionService.analyze_student_performance(student_id, campaign_id)

        gaps = []
        for weak_skill_id in analysis['weak_skills']:
            skill = Skill.objects.get(id=weak_skill_id)
            root_cause = analysis['root_causes'].get(weak_skill_id)

            gap = {
                'skill': {
                    'id': skill.id,
                    'name': skill.name,
                },
                'mastery': analysis['skill_mastery'].get(weak_skill_id),
                'root_cause': root_cause,
            }
            gaps.append(gap)

        return sorted(gaps, key=lambda x: x['mastery'])

    @staticmethod
    def calculate_class_statistics(campaign_id):
        """Calculate overall class performance statistics."""
        attempts = Attempt.objects.filter(campaign_id=campaign_id)
        total_attempts = attempts.count()

        if total_attempts == 0:
            return {
                'total_students': 0,
                'avg_score': 0,
                'completed_count': 0,
                'completion_rate': 0,
            }

        completed = attempts.filter(status='evaluated').count()
        percentages = attempts.filter(percentage__isnull=False).values_list('percentage', flat=True)
        avg_score = sum(percentages) / len(percentages) if percentages else 0

        return {
            'total_students': total_attempts,
            'avg_score': round(avg_score, 2),
            'completed_count': completed,
            'completion_rate': round((completed / total_attempts * 100), 2) if total_attempts > 0 else 0,
        }
