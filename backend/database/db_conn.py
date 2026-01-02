import psycopg2
from psycopg2.extras import RealDictCursor

def get_connection():
    # Return a new database connection
    return psycopg2.connect(
        host="localhost",
        port=5432,
        dbname="branch_out",
        user="groupuser",
        password="branch-40873-out"
    )

def create_cursor(conn):
    # Return a new cursor
    return conn.cursor(cursor_factory=RealDictCursor)
