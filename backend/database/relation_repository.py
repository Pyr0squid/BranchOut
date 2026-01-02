from database.db_conn import get_connection
from models.relation import Relation

class RelationRepository:
    def __init__(self):
        self.conn = get_connection()

    # Create a new relation
    def insert(self, relation: Relation) -> None:
        """Insert a new parent-child relation."""
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO Relationship (person1_id, person2_id, relation)
                VALUES (%s, %s, %s)
            """, (relation.person1_id, relation.person2_id, relation.relation))
        self.conn.commit()

    # Retrieve a relation by child and parent IDs
    def get_by_child_parent(self, person1_id: int, person2_id: int) -> Relation | None:
        """Get a relation by child and parent IDs."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT person1_id, person2_id, relation
                FROM Relationship
                WHERE person1_id = %s AND person2_id = %s
            """, (person1_id, person2_id))
            row = cur.fetchone()
            if row:
                return Relation(*row)
        return None

    def get_all(self) -> list[Relation]:
        """Return all relations."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT person1_id, person2_id, relation FROM Relationship")
            rows = cur.fetchall()
            return [Relation(*row) for row in rows]

    # Update relation type
    def update(self, person1_id: int, person2_id: int, new_relation: str) -> bool:
        """Update the relation type. Returns True if updated."""
        with self.conn.cursor() as cur:
            cur.execute("""
                UPDATE Relationship
                SET relation = %s
                WHERE person1_id = %s AND person2_id = %s
            """, (new_relation, person1_id, person2_id))
            updated = cur.rowcount > 0
        self.conn.commit()
        return updated

    # Delete relations by IDs of child and parent
    def delete(self, person1_id: int, person2_id: int) -> bool:
        """Delete a parent-child relation. Returns True if deleted."""
        with self.conn.cursor() as cur:
            cur.execute("""
                DELETE FROM Relationship
                WHERE person1_id = %s AND person2_id = %s
            """, (person1_id, person2_id))
            deleted = cur.rowcount > 0
        self.conn.commit()
        return deleted

    # Search relations by arbitrary fields
    def search(self, **kwargs) -> list[Relation]:
        """
        Search relations by any combination of fields.
        Example: search(person1_id=1), search(person2_id=2), search(relation="biological")
        """
        if not kwargs:
            return self.get_all()

        query = "SELECT person1_id, person2_id, relation FROM Relationship WHERE "
        conditions = []
        values = []
        for field, value in kwargs.items():
            conditions.append(f"{field} = %s")
            values.append(value)
        query += " AND ".join(conditions)

        with self.conn.cursor() as cur:
            cur.execute(query, tuple(values))
            rows = cur.fetchall()
            return [Relation(*row) for row in rows]
        
    # Close DB connection
    def close(self):
        self.conn.close()
