import logging
from django.conf import settings
from neo4j_client.graph_manager import GraphManager

logger = logging.getLogger(__name__)

_graph_manager = None


def get_graph_manager():
    """Singleton pattern for GraphManager."""
    global _graph_manager
    if _graph_manager is None:
        _graph_manager = GraphManager(
            uri=settings.NEO4J_URI,
            user=settings.NEO4J_USER,
            password=settings.NEO4J_PASSWORD
        )
    return _graph_manager


class SkillGraphService:
    """Service layer for skill graph operations."""

    @staticmethod
    def sync_skill_to_neo4j(skill):
        """Sync a skill from PostgreSQL to Neo4j."""
        try:
            graph_manager = get_graph_manager()
            graph_manager.create_skill_node(
                skill_id=skill.id,
                skill_name=skill.name,
                difficulty_level=skill.difficulty_level,
                subject=skill.subject
            )
            logger.info(f"Synced skill {skill.id} to Neo4j")
        except Exception as e:
            logger.error(f"Error syncing skill to Neo4j: {str(e)}")

    @staticmethod
    def sync_relationship_to_neo4j(skill_relationship):
        """Sync a skill relationship to Neo4j."""
        try:
            graph_manager = get_graph_manager()
            rel_type = 'PREREQUISITE_FOR' if skill_relationship.relationship_type == 'prerequisite' else 'RELATED_TO'
            graph_manager.create_relationship(
                prerequisite_id=skill_relationship.prerequisite_skill_id,
                dependent_id=skill_relationship.dependent_skill_id,
                relationship_type=rel_type
            )
            logger.info(f"Synced relationship to Neo4j")
        except Exception as e:
            logger.error(f"Error syncing relationship to Neo4j: {str(e)}")

    @staticmethod
    def find_learning_path(start_skill_id, end_skill_id):
        """Find learning path between two skills."""
        try:
            graph_manager = get_graph_manager()
            path = graph_manager.find_learning_path(start_skill_id, end_skill_id)
            return path
        except Exception as e:
            logger.error(f"Error finding learning path: {str(e)}")
            return []

    @staticmethod
    def get_skill_prerequisites(skill_id):
        """Get all prerequisite skills."""
        try:
            graph_manager = get_graph_manager()
            prerequisites = graph_manager.get_prerequisites(skill_id)
            return prerequisites
        except Exception as e:
            logger.error(f"Error getting prerequisites: {str(e)}")
            return []

    @staticmethod
    def get_skill_dependents(skill_id):
        """Get all dependent skills."""
        try:
            graph_manager = get_graph_manager()
            dependents = graph_manager.get_dependents(skill_id)
            return dependents
        except Exception as e:
            logger.error(f"Error getting dependents: {str(e)}")
            return []

    @staticmethod
    def remove_skill_from_neo4j(skill_id):
        """Remove a skill from Neo4j."""
        try:
            graph_manager = get_graph_manager()
            graph_manager.delete_skill_node(skill_id)
            logger.info(f"Removed skill {skill_id} from Neo4j")
        except Exception as e:
            logger.error(f"Error removing skill from Neo4j: {str(e)}")

    @staticmethod
    def remove_relationship_from_neo4j(prerequisite_id, dependent_id):
        """Remove a relationship from Neo4j."""
        try:
            graph_manager = get_graph_manager()
            graph_manager.delete_relationship(prerequisite_id, dependent_id)
            logger.info(f"Removed relationship from Neo4j")
        except Exception as e:
            logger.error(f"Error removing relationship from Neo4j: {str(e)}")

    @staticmethod
    def get_graph_statistics():
        """Get skill graph statistics."""
        try:
            graph_manager = get_graph_manager()
            stats = graph_manager.get_skill_graph_stats()
            return stats
        except Exception as e:
            logger.error(f"Error getting graph stats: {str(e)}")
            return {}
