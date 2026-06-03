import logging
from neo4j import GraphDatabase
from core.exceptions import Neo4jConnectionError

logger = logging.getLogger(__name__)


class GraphManager:
    """Manager for Neo4j skill graph operations."""

    def __init__(self, uri, user, password):
        self.uri = uri
        self.user = user
        self.password = password
        self.driver = None
        self.connect()

    def connect(self):
        """Establish connection to Neo4j."""
        try:
            self.driver = GraphDatabase.driver(
                self.uri,
                auth=(self.user, self.password),
                encrypted=False
            )
            self.driver.verify_connectivity()
            logger.info("Connected to Neo4j successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {str(e)}")
            raise Neo4jConnectionError("Unable to connect to Neo4j database.")

    def close(self):
        """Close Neo4j connection."""
        if self.driver:
            self.driver.close()

    def create_skill_node(self, skill_id, skill_name, difficulty_level, subject):
        """Create a skill node in Neo4j."""
        with self.driver.session() as session:
            query = """
            CREATE (s:Skill {id: $id, name: $name, difficulty: $difficulty, subject: $subject, created_at: datetime()})
            RETURN s
            """
            try:
                result = session.run(
                    query,
                    id=skill_id,
                    name=skill_name,
                    difficulty=difficulty_level,
                    subject=subject
                )
                node = result.single()
                logger.info(f"Created skill node: {skill_name}")
                return node
            except Exception as e:
                logger.error(f"Error creating skill node: {str(e)}")
                raise Neo4jConnectionError("Error creating skill in Neo4j.")

    def create_relationship(self, prerequisite_id, dependent_id, relationship_type='PREREQUISITE_FOR'):
        """Create a relationship between two skills."""
        with self.driver.session() as session:
            query = f"""
            MATCH (p:Skill {{id: $prereq_id}})
            MATCH (d:Skill {{id: $dep_id}})
            CREATE (p)-[r:{relationship_type}]->(d)
            RETURN r
            """
            try:
                result = session.run(
                    query,
                    prereq_id=prerequisite_id,
                    dep_id=dependent_id
                )
                rel = result.single()
                logger.info(f"Created relationship: {prerequisite_id} -> {dependent_id}")
                return rel
            except Exception as e:
                logger.error(f"Error creating relationship: {str(e)}")
                raise Neo4jConnectionError("Error creating relationship in Neo4j.")

    def find_learning_path(self, start_skill_id, end_skill_id):
        """Find shortest learning path between two skills."""
        with self.driver.session() as session:
            query = """
            MATCH path = shortestPath((start:Skill {id: $start_id})-[:PREREQUISITE_FOR*]->(end:Skill {id: $end_id}))
            RETURN [node IN nodes(path) | node.name] as skills_path
            """
            try:
                result = session.run(
                    query,
                    start_id=start_skill_id,
                    end_id=end_skill_id
                )
                record = result.single()
                if record:
                    return record['skills_path']
                return []
            except Exception as e:
                logger.error(f"Error finding learning path: {str(e)}")
                return []

    def get_prerequisites(self, skill_id, depth=None):
        """Get all prerequisites for a skill."""
        with self.driver.session() as session:
            if depth:
                query = """
                MATCH (s:Skill {id: $skill_id})<-[:PREREQUISITE_FOR*1..?]-(p:Skill)
                RETURN DISTINCT p.id as id, p.name as name, p.difficulty as difficulty
                """
            else:
                query = """
                MATCH (s:Skill {id: $skill_id})<-[:PREREQUISITE_FOR*]-(p:Skill)
                RETURN DISTINCT p.id as id, p.name as name, p.difficulty as difficulty
                """
            try:
                result = session.run(query, skill_id=skill_id)
                return [dict(record) for record in result]
            except Exception as e:
                logger.error(f"Error getting prerequisites: {str(e)}")
                return []

    def get_dependents(self, skill_id, depth=None):
        """Get all skills dependent on this skill."""
        with self.driver.session() as session:
            if depth:
                query = """
                MATCH (s:Skill {id: $skill_id})-[:PREREQUISITE_FOR*1..]-(d:Skill)
                RETURN DISTINCT d.id as id, d.name as name, d.difficulty as difficulty
                """
            else:
                query = """
                MATCH (s:Skill {id: $skill_id})-[:PREREQUISITE_FOR*]-(d:Skill)
                RETURN DISTINCT d.id as id, d.name as name, d.difficulty as difficulty
                """
            try:
                result = session.run(query, skill_id=skill_id)
                return [dict(record) for record in result]
            except Exception as e:
                logger.error(f"Error getting dependents: {str(e)}")
                return []

    def delete_skill_node(self, skill_id):
        """Delete a skill node and its relationships."""
        with self.driver.session() as session:
            query = "MATCH (s:Skill {id: $id}) DETACH DELETE s"
            try:
                session.run(query, id=skill_id)
                logger.info(f"Deleted skill node: {skill_id}")
            except Exception as e:
                logger.error(f"Error deleting skill node: {str(e)}")
                raise Neo4jConnectionError("Error deleting skill from Neo4j.")

    def delete_relationship(self, prerequisite_id, dependent_id):
        """Delete a relationship between two skills."""
        with self.driver.session() as session:
            query = """
            MATCH (p:Skill {id: $prereq_id})-[r:PREREQUISITE_FOR]->(d:Skill {id: $dep_id})
            DELETE r
            """
            try:
                session.run(
                    query,
                    prereq_id=prerequisite_id,
                    dep_id=dependent_id
                )
                logger.info(f"Deleted relationship: {prerequisite_id} -> {dependent_id}")
            except Exception as e:
                logger.error(f"Error deleting relationship: {str(e)}")
                raise Neo4jConnectionError("Error deleting relationship from Neo4j.")

    def get_skill_graph_stats(self):
        """Get statistics about the skill graph."""
        with self.driver.session() as session:
            queries = {
                'total_skills': 'MATCH (s:Skill) RETURN count(s) as count',
                'total_relationships': 'MATCH ()-[r:PREREQUISITE_FOR]->() RETURN count(r) as count',
                'orphan_skills': 'MATCH (s:Skill) WHERE NOT (s)-[:PREREQUISITE_FOR]-() AND NOT ()-[:PREREQUISITE_FOR]-(s) RETURN count(s) as count',
            }

            stats = {}
            try:
                for key, query in queries.items():
                    result = session.run(query)
                    record = result.single()
                    stats[key] = record['count'] if record else 0
                return stats
            except Exception as e:
                logger.error(f"Error getting graph stats: {str(e)}")
                return {}
