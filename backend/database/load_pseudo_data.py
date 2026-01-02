import pandas as pd
import math
from models.person import Person
from models.relation import Relation
from database.person_repository import PersonRepository
from database.relation_repository import RelationRepository

# Helper functions
def clean_value(value):
    """Convert NaN, NaT, or empty strings to None for SQL insertion."""
    if value is None:
        return None
    # pandas missing values
    if isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, pd._libs.tslibs.nattype.NaTType):
        return None
    if isinstance(value, str) and value.strip() == "":
        return None
    return value

def to_date(value):
    """Convert pandas Timestamp or string to datetime.date, None if invalid."""
    value = clean_value(value)
    if value is None:
        return None
    if isinstance(value, pd.Timestamp):
        return value.date()
    return value  # assume string in 'YYYY-MM-DD' format is okay

# ----------------------------

# Load people
def load_people(file_path="start_data.xlsx"):
    df = pd.read_excel(file_path, sheet_name="Person")
    person_repo = PersonRepository()
    excel_to_db_id = {}

    for idx, row in df.iterrows():
        # Ensure required fields
        first_name = clean_value(row.get("first_name"))
        last_name = clean_value(row.get("last_name"))
        if not first_name or not last_name:
            print(f"Skipping row {idx}: missing required first_name or last_name")
            continue

        person = Person(
            first_name=first_name,
            middle_name=clean_value(row.get("middle_name")),
            last_name=last_name,
            maiden_name=clean_value(row.get("maiden_name")),
            birthday=to_date(row.get("birthday")),
            sex=clean_value(row.get("sex")),
            birth_location=clean_value(row.get("birth_location")),
            death_date=to_date(row.get("death_date")),
            death_location=clean_value(row.get("death_location")),
            country_of_origin=clean_value(row.get("country_of_origin")),
            education_degree=clean_value(row.get("education_degree")),
            misc_info=clean_value(row.get("misc_info")),
        )

        new_id = person_repo.insert(person)
        excel_to_db_id[row.get("excel_id", idx)] = new_id
        print(f"Inserted {first_name} {last_name} as ID {new_id}")

    person_repo.close()
    return excel_to_db_id

# Load relations
def load_relations(file_path="start_data.xlsx", excel_to_db_id=None):
    df = pd.read_excel(file_path, sheet_name="Relation")
    relation_repo = RelationRepository()

    for idx, row in df.iterrows():
        person1_excel_id = row.get("person1_id")
        person2_excel_id = row.get("person2_id")

        person1_id = excel_to_db_id.get(person1_excel_id - 1)
        person2_id = excel_to_db_id.get(person2_excel_id - 1)

        if not person1_id or not person2_id:
            print(f"Skipping relation row {idx}: missing mapped IDs")
            continue

        relation = Relation(
            person1_id=person1_id,
            person2_id=person2_id,
            relation=clean_value(row.get("relation")) or "biological"
        )
        relation_repo.insert(relation)
        print(f"Inserted relation: person1 {person1_id} -> person2 {person2_id}")

    relation_repo.close()

# Load all data from excel file

def load_all(file_path="start_data.xlsx"):
    excel_to_db_id = load_people(file_path)
    load_relations(file_path, excel_to_db_id)


if __name__ == "__main__":
    load_all("start_data.xlsx")
