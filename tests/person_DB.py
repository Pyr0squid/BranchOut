from tests.person import Person

class PersonDB:
	"""A very small, test-friendly PersonDB wrapper used by tests.

	This implementation intentionally uses the SQL strings and parameter
	shapes the existing tests expect (question-mark placeholders and
	simple tuples) so the tests can mock the DB connection and assert
	on calls.
	"""

	def __init__(self, connection):
		self.conn = connection

	def save_person(self, person: Person):
		cursor = self.conn.cursor()
		sql = (
			"INSERT INTO people (first_name, last_name, birth_year) VALUES (?, ?, ?)"
		)
		data = (person.first_name, person.last_name, person.birth_year)
		cursor.execute(sql, data)
		self.conn.commit()

	def get_person_by_id(self, person_id: int):
		cursor = self.conn.cursor()
		cursor.execute("SELECT * FROM people WHERE id = ?", (person_id,))
		row = cursor.fetchone()
		if row is None:
			return None
		# Expecting row as (id, first_name, last_name, birth_year) per tests
		return Person(first_name=row[1], last_name=row[2], birth_year=row[3], id=row[0])

	def update_person(self, person: Person):
		cursor = self.conn.cursor()
		sql = (
			"UPDATE people SET first_name = ?, last_name = ?, birth_year = ? WHERE id = ?"
		)
		data = (person.first_name, person.last_name, person.birth_year, person.id)
		cursor.execute(sql, data)
		self.conn.commit()

	def delete_person(self, person_id: int):
		cursor = self.conn.cursor()
		cursor.execute("DELETE FROM people WHERE id = ?", (person_id,))
		self.conn.commit()


def merge_databases(target_conn, source_conn):
	"""
	Merge rows from source_conn into target_conn.

	This is a test-oriented helper that implements a simple merge policy:
	- For each row in source (id, first_name, last_name, birth_year),
	  if target has no row with the same id, insert it and count as merged.
	- If target already has the id, count as a conflict and do not insert.

	Returns a summary dict: {'merged': n, 'conflicts': m}
	"""
	target_cursor = target_conn.cursor()
	source_cursor = source_conn.cursor()

	source_rows = source_cursor.fetchall() or []

	merged = 0
	conflicts = 0

	for row in source_rows:
		# row expected as (id, first_name, last_name, birth_year)
		rid = row[0]
		target_cursor.execute("SELECT * FROM people WHERE id = ?", (rid,))
		existing = target_cursor.fetchone()
		if existing is None:
			insert_sql = "INSERT INTO people (id, first_name, last_name, birth_year) VALUES (?, ?, ?, ?)"
			target_cursor.execute(insert_sql, (row[0], row[1], row[2], row[3]))
			target_conn.commit()
			merged += 1
		else:
			conflicts += 1

	# Return a summary including an explicit flag that identity/fuzzy
	# matching is not implemented yet. This allows tests and callers to
	# distinguish between id-based merges and full identity-aware merges.
	return {'merged': merged, 'conflicts': conflicts, 'identity_matching': False}
