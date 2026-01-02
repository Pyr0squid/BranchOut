from database.db_conn import get_connection
from models.person import Person

class PersonRepository:
    def __init__(self):
        self.conn = get_connection()

    # Insert a person to the Person table
    def insert(self, person: Person) -> int:
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO Person (
                    first_name, middle_name, last_name, maiden_name, birthday, sex, birth_location,
                    death_date, death_location, country_of_origin, education_degree, misc_info
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (
                person.first_name, person.middle_name, person.last_name, person.maiden_name, person.birthday, person.sex, person.birth_location,
                person.death_date, person.death_location, person.country_of_origin, person.education_degree, person.misc_info
            ))
            new_id = cur.fetchone()[0]
        self.conn.commit()
        return new_id

    # Search for a person by ID
    def get_by_id(self, person_id: int) -> Person | None:
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM Person WHERE id = %s", (person_id,))
            row = cur.fetchone()
            if row:
                return Person(
                    id=row[0], first_name=row[1], middle_name=row[2], last_name=row[3], maiden_name=row[4],
                    birthday=row[5], sex=row[6], birth_location=row[7], death_date=row[8],
                    death_location=row[9], country_of_origin=row[10],
                    education_degree=row[11], misc_info=row[12]
                )
        return None

    def get_all(self) -> list[Person]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM Person")
            rows = cur.fetchall()
            return [self._row_to_person(row) for row in rows]

    # Update a person's details
    def update(self, person_id: int, updated_person: Person) -> bool:
        with self.conn.cursor() as cur:
            cur.execute("""
                UPDATE Person
                SET first_name=%s, middle_name=%s, last_name=%s, maiden_name=%s, birthday=%s, sex=%s,
                    birth_location=%s, death_date=%s, death_location=%s,
                    country_of_origin=%s, education_degree=%s, misc_info=%s
                WHERE id=%s
            """, (
                updated_person.first_name, updated_person.middle_name, updated_person.last_name, updated_person.maiden_name,
                updated_person.birthday, updated_person.sex, updated_person.birth_location, updated_person.death_date,
                updated_person.death_location, updated_person.country_of_origin,
                updated_person.education_degree, updated_person.misc_info, person_id
            ))
            updated = cur.rowcount > 0
        self.conn.commit()
        return updated

    # Delete a person by ID
    def delete(self, person_id: int) -> bool:
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM Person WHERE id = %s", (person_id,))
            deleted = cur.rowcount > 0
        self.conn.commit()
        return deleted

    # Search persons by arbitrary fields
    def search(self, **kwargs) -> list[Person]:
        """
        Search persons by arbitrary fields.
        Example: search(first_name="Tom", birth_location="Missouri")
        """
        if not kwargs:
            return self.get_all()

        query = "SELECT * FROM Person WHERE "
        conditions = []
        values = []
        for field, value in kwargs.items():
            conditions.append(f"{field} = %s")
            values.append(value)

        query += " AND ".join(conditions)

        with self.conn.cursor() as cur:
            cur.execute(query, tuple(values))
            rows = cur.fetchall()
            persons = []
            for row in rows:
                persons.append(Person(
                    id=row[0],          # first column is 'id'
                    first_name=row[1],
                    middle_name=row[2],
                    last_name=row[3],
                    maiden_name=row[4],
                    birthday=row[5],
                    sex=row[6],
                    birth_location=row[7],
                    death_date=row[8],
                    death_location=row[9],
                    country_of_origin=row[10],
                    education_degree=row[11],
                    misc_info=row[12]
                ))
            return persons

    def check_duplicate(self)   -> list[Person]:
        # Check for duplicate first & last names / birthday, returns first, last, birthday of duplicates
        with self.conn.cursor() as cur:
            cur.execute("""SELECT * FROM Person""")
            People = []
            for row in cur.fetchall():
                People.append(self._row_to_person(row))
            duplicates = []
            for person in People:
                f_name = person.first_name
                l_name = person.last_name
                b_day = person.birthday
                People.remove(person)
                for check_person in People:
                    if person.id != check_person.id:
                        if f_name == check_person.first_name and l_name == check_person.last_name and b_day == check_person.birthday:
                            print("Duplicate found:", person.first_name, person.last_name, "MATCHED TO", check_person.first_name, check_person.last_name)
                            duplicates.append([[person.first_name, person.last_name, person.birthday], [check_person.first_name, check_person.last_name, check_person.birthday]])

            print("Duplicate count:", len(duplicates))
            return duplicates

    # Utility to convert a DB row to a Person object
    def _row_to_person(self, row) -> Person:
        return Person(
            id=row[0], first_name=row[1], middle_name=row[2], last_name=row[3], maiden_name=row[4],
            birthday=row[5], sex=row[6], birth_location=row[7], death_date=row[8],
            death_location=row[9], country_of_origin=row[10],
            education_degree=row[11], misc_info=row[12]
        )

    # Close DB connection
    def close(self):
        self.conn.close()
