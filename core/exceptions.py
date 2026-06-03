from rest_framework.exceptions import APIException
from rest_framework import status


class SkillGraphError(APIException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = "Error processing skill graph."
    default_code = "skill_graph_error"


class Neo4jConnectionError(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "Unable to connect to Neo4j database."
    default_code = "neo4j_error"


class AIServiceError(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "AI service is unavailable."
    default_code = "ai_service_error"


class InvalidAccessCode(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Invalid access code provided."
    default_code = "invalid_access_code"


class CampaignNotActive(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Campaign is not active."
    default_code = "campaign_not_active"


class StudentAlreadyJoined(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Student has already joined this campaign."
    default_code = "already_joined"


class NoAttemptInProgress(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "No attempt in progress for this campaign."
    default_code = "no_attempt"


class AttempSubmissionError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Error submitting attempt response."
    default_code = "submission_error"


class RootCauseAnalysisError(APIException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = "Error analyzing root causes."
    default_code = "analysis_error"
