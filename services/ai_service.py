import logging
import json
from abc import ABC, abstractmethod
from django.conf import settings
import openai
import google.generativeai as genai

logger = logging.getLogger(__name__)


class BaseAIService(ABC):
    """Abstract base class for AI service implementations."""

    @abstractmethod
    def auto_skill_tagging(self, question_text):
        """Suggest skills, difficulty, and Bloom level for a question."""
        pass

    @abstractmethod
    def generate_feedback(self, question_text, student_answer, correct_answer, skills, mastery_data):
        """Generate personalized feedback for a student."""
        pass

    @abstractmethod
    def generate_teacher_insights(self, campaign_analysis):
        """Generate high-level insights for teachers."""
        pass


class OpenAIService(BaseAIService):
    """OpenAI GPT-4 based AI service."""

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.model = settings.OPENAI_MODEL
        openai.api_key = self.api_key

    def auto_skill_tagging(self, question_text):
        """Suggest skills using GPT-4."""
        try:
            prompt = f"""
            Analyze the following educational question and suggest:
            1. Relevant skills (mathematical, scientific, etc.)
            2. Difficulty level (1-5)
            3. Bloom's taxonomy level (remember, understand, apply, analyze, evaluate, create)

            Question: {question_text}

            Return JSON format:
            {{"skills": ["skill1", "skill2"], "difficulty": 3, "bloom_level": "apply"}}
            """

            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=200
            )

            result_text = response['choices'][0]['message']['content']
            result = json.loads(result_text)
            return result
        except Exception as e:
            logger.error(f"OpenAI auto skill tagging error: {str(e)}")
            return {'skills': [], 'difficulty': 3, 'bloom_level': 'understand'}

    def generate_feedback(self, question_text, student_answer, correct_answer, skills, mastery_data):
        """Generate feedback using GPT-4."""
        try:
            skill_context = ", ".join([f"{s['name']} ({s['mastery']}%)" for s in skills])

            prompt = f"""
            Generate personalized, encouraging feedback for a student based on:
            - Question: {question_text}
            - Student's Answer: {student_answer}
            - Correct Answer: {correct_answer}
            - Relevant Skills: {skill_context}

            Provide:
            1. Encouragement
            2. Explanation of the correct answer
            3. Specific areas to focus on
            4. Next learning steps

            Keep it concise and actionable.
            """

            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=300
            )

            feedback = response['choices'][0]['message']['content']
            return feedback
        except Exception as e:
            logger.error(f"OpenAI feedback generation error: {str(e)}")
            return "Great effort! Review the solution and try similar problems to master this concept."

    def generate_teacher_insights(self, campaign_analysis):
        """Generate teacher insights from campaign data."""
        try:
            prompt = f"""
            Analyze the following class performance data and generate actionable insights:

            {json.dumps(campaign_analysis, indent=2)}

            Provide:
            1. Overall class performance summary
            2. Key learning gaps
            3. Students needing intervention
            4. Recommended focus areas
            5. Success patterns

            Be concise and practical.
            """

            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=500
            )

            insights = response['choices'][0]['message']['content']
            return insights
        except Exception as e:
            logger.error(f"OpenAI insights generation error: {str(e)}")
            return "Unable to generate insights at this time. Please check the analytics dashboard."


class GeminiService(BaseAIService):
    """Google Gemini based AI service."""

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro')

    def auto_skill_tagging(self, question_text):
        """Suggest skills using Gemini."""
        try:
            prompt = f"""
            Analyze the following educational question and suggest:
            1. Relevant skills (mathematical, scientific, etc.)
            2. Difficulty level (1-5)
            3. Bloom's taxonomy level (remember, understand, apply, analyze, evaluate, create)

            Question: {question_text}

            Return JSON format:
            {{"skills": ["skill1", "skill2"], "difficulty": 3, "bloom_level": "apply"}}
            """

            response = self.model.generate_content(prompt)
            result_text = response.text
            result = json.loads(result_text)
            return result
        except Exception as e:
            logger.error(f"Gemini auto skill tagging error: {str(e)}")
            return {'skills': [], 'difficulty': 3, 'bloom_level': 'understand'}

    def generate_feedback(self, question_text, student_answer, correct_answer, skills, mastery_data):
        """Generate feedback using Gemini."""
        try:
            skill_context = ", ".join([f"{s['name']} ({s['mastery']}%)" for s in skills])

            prompt = f"""
            Generate personalized, encouraging feedback for a student based on:
            - Question: {question_text}
            - Student's Answer: {student_answer}
            - Correct Answer: {correct_answer}
            - Relevant Skills: {skill_context}

            Provide feedback that is helpful and motivating.
            """

            response = self.model.generate_content(prompt)
            feedback = response.text
            return feedback
        except Exception as e:
            logger.error(f"Gemini feedback generation error: {str(e)}")
            return "Great effort! Review the solution and try similar problems to master this concept."

    def generate_teacher_insights(self, campaign_analysis):
        """Generate teacher insights from campaign data."""
        try:
            prompt = f"""
            Analyze this class performance data and generate actionable insights for the teacher:

            {json.dumps(campaign_analysis, indent=2)}

            Be concise, practical, and focused on actionable recommendations.
            """

            response = self.model.generate_content(prompt)
            insights = response.text
            return insights
        except Exception as e:
            logger.error(f"Gemini insights generation error: {str(e)}")
            return "Unable to generate insights at this time. Please check the analytics dashboard."


class AIServiceFactory:
    """Factory for creating AI service instances."""

    _service_instance = None

    @staticmethod
    def get_service(provider=None):
        """Get AI service instance (singleton pattern)."""
        if provider is None:
            provider = settings.AI_PROVIDER

        if provider == 'gemini':
            if not settings.GEMINI_API_KEY:
                logger.warning("Gemini API key not configured, falling back to OpenAI")
                provider = 'openai'
            else:
                return GeminiService()

        if provider == 'openai':
            if not settings.OPENAI_API_KEY:
                logger.warning("OpenAI API key not configured")
                return MockAIService()
            else:
                return OpenAIService()

        return MockAIService()


class MockAIService(BaseAIService):
    """Mock AI service for testing without API keys."""

    def auto_skill_tagging(self, question_text):
        """Return mock skill tagging."""
        return {
            'skills': ['Problem Solving'],
            'difficulty': 3,
            'bloom_level': 'apply'
        }

    def generate_feedback(self, question_text, student_answer, correct_answer, skills, mastery_data):
        """Return mock feedback."""
        return "Good attempt! Review the fundamentals and try similar problems."

    def generate_teacher_insights(self, campaign_analysis):
        """Return mock insights."""
        return "Class performance is being tracked. Use the analytics dashboard for detailed insights."
