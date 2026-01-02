from database.load_pseudo_data import load_all
from models.person import Person
from models.relation import Relation
from database.person_repository import PersonRepository
from database.relation_repository import RelationRepository

def main():
    # Load pseudo data from Excel
    print("Loading pseudo data from Excel...")
    load_all("start_data.xlsx")
    print("Finished loading pseudo data.\n")

    person_repo = PersonRepository()

    # Create a new person
    new_person = Person(first_name="Alice", last_name="Johnson", birthday="1990-05-15")
    new_id = person_repo.insert(new_person)
    print(f"Inserted new person: {new_person.first_name} {new_person.last_name}, ID {new_id}")

    # Modify the person
    new_person.last_name = "Smith"
    updated = person_repo.update(new_id, new_person)
    print(f"Updated person ID {new_id}: {updated}")

    # Delete the person
    deleted = person_repo.delete(new_id)
    print(f"Deleted person ID {new_id}: {deleted}")

    # Search for a person
    search_results = person_repo.search(first_name="Henry", last_name="Smith")
    print("\nSearch results for 'Henry Smith':")
    for person in search_results:
        print(f"ID {person.id}: {person.first_name} {person.last_name}, Birthday: {person.birthday}")

    # Create a duplicate person
    new_person = Person(first_name="Alice", last_name="Smith", birthday="1984-05-01")
    new_id = person_repo.insert(new_person)
    print(f"Inserted duplicate person: {new_person.first_name} {new_person.last_name}, ID {new_id}")

    # Check for duplacte first & last names / birthday
    duplicates = person_repo.check_duplicate()
    print("\nDuplicate entries (same first name, last name, and birthday):")
    for person in duplicates:
        print(person)

    # Close repository
    person_repo.close()

    # -------------------------------

    relation_repo = RelationRepository()

    # Create a new relation (assuming person IDs 1 and 2 exist in the DB)
    new_relation = Relation(person1_id=1, person2_id=2, relation="biological")
    relation_repo.insert(new_relation)
    print(f"Inserted relation: child {new_relation.person1_id} -> parent {new_relation.person2_id}")

    # Modify the relation
    updated_relation = relation_repo.update(person1_id=1, person2_id=2, new_relation="adopted")
    print(f"Updated relation: child 1 -> parent 2: {updated_relation}")

    # Delete the relation
    deleted_relation = relation_repo.delete(person1_id=1, person2_id=2)
    print(f"Deleted relation: child 1 -> parent 2: {deleted_relation}")

    # Close repository
    relation_repo.close()

if __name__ == "__main__":
    main()
