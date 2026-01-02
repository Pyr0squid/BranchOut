import pytest
from tests.person import Person

def test_person_creation():
    """Make sure that a person object can be created properly"""

    first_name = "Jane"
    last_name = "Doe"

    person = Person(first_name=first_name, last_name=last_name, birth_year=2002)

    assert person.first_name == "Jane"
    assert person.last_name == "Doe"
    assert person.birth_year == 2002

def test_person_has_last_name():
    """Make sure that required fields are filled"""
    with pytest.raises(ValueError, match="Last name is required"):
        Person(first_name="Jane", last_name=None)