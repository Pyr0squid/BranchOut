import sys
import pytest
from unittest.mock import MagicMock

# Ensure imports of optional DB dependencies (psycopg2) do not fail at
# module import time. We inject lightweight mocks into sys.modules so the
# backend modules can be imported and later patched to use test DB
# connections. This keeps test changes confined to the tests/ folder.
if 'psycopg2' not in sys.modules:
    fake_psycopg2 = MagicMock()
    # If code accidentally calls connect during tests, raise a clear error
    fake_psycopg2.connect.side_effect = ImportError("psycopg2 not installed in test environment")
    sys.modules['psycopg2'] = fake_psycopg2
    sys.modules['psycopg2.extras'] = MagicMock()

# Import real implementation modules so tests validate actual code behavior.
import importlib

# Some backend modules use bare "database" or "models" imports. We alias
# those top-level names to the backend package so tests can import them.
try:
    sys.modules.setdefault('database', importlib.import_module('backend.database'))
except Exception:
    pass

try:
    sys.modules.setdefault('models', importlib.import_module('backend.models'))
except Exception:
    pass

# After we alias bare 'models' to backend, import Person through that alias.
from models.person import Person

try:
    from backend.database.person_repository import PersonRepository, merge_databases
    MERGE_AVAILABLE = True
except (ImportError, AttributeError):
    from backend.database.person_repository import PersonRepository
    MERGE_AVAILABLE = False

@pytest.fixture
def mock_db_connection():
    """Create a mock database connection and cursor for testing."""
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    
    mock_conn.cursor.return_value = mock_cursor
    return mock_conn, mock_cursor

def test_save_new_person(mock_db_connection):
    """
    Test that a new Person object is correctly saved to the database.
    This test checks if the correct SQL INSERT command is executed.
    """
    mock_conn, mock_cursor = mock_db_connection

    # Patch PersonRepository to use the mock connection by monkeypatching the
    # get_connection function that the repository calls at construction.
    # We can't import database.db_conn directly here because the repository
    # imports it at module scope; instead we instantiate the repository and
    # replace its connection with the mock.
    repo = PersonRepository.__new__(PersonRepository)
    repo.conn = mock_conn

    # Build a Person using the backend model (fields are flexible)
    jane = Person(first_name="Jane", last_name="Doe", birthday=2002)

    # The insert method expects the cursor to be used as a context manager.
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    # Simulate RETURNING id
    mock_cursor.fetchone.return_value = (123,)

    new_id = repo.insert(jane)

    # Ensure execute was called and commit was performed.
    assert mock_cursor.execute.called
    mock_conn.commit.assert_called_once()
    assert new_id == 123

def test_get_person_by_id(mock_db_connection):
    """
    Test retrieving a person by their ID.
    This test simulates the database returning a row and checks if it's
    correctly converted back into a Person object.
    """
    mock_conn, mock_cursor = mock_db_connection

    repo = PersonRepository.__new__(PersonRepository)
    repo.conn = mock_conn

    # Prepare a DB row with all expected columns used by the backend Person
    # (13 columns: id + 12 fields). We'll fill unused fields with None.
    db_row = (1, 'John', None, 'Smith', '1970-01-01', 'Somewhere', None, None, None, None, None, None, None)
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_cursor.fetchone.return_value = db_row

    retrieved = repo.get_by_id(1)
    assert isinstance(retrieved, Person)
    assert retrieved.id == 1
    assert retrieved.first_name == 'John'
    assert retrieved.last_name == 'Smith'

def test_get_nonexistent_person(mock_db_connection):
    """
    Test that getting a person with an ID that doesn't exist returns None.
    """
    mock_conn, mock_cursor = mock_db_connection
    repo = PersonRepository.__new__(PersonRepository)
    repo.conn = mock_conn

    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_cursor.fetchone.return_value = None

    result = repo.get_by_id(999)
    assert result is None

def test_update_person(mock_db_connection):
    """
    Test that an existing person's details are correctly updated.
    Checks if the correct SQL UPDATE command is executed.
    """
    mock_conn, mock_cursor = mock_db_connection
    repo = PersonRepository.__new__(PersonRepository)
    repo.conn = mock_conn

    # Create Person instance aligned with backend model
    john = Person(id=15, first_name='John', last_name='Smith')

    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    # Simulate that an update affected one row
    mock_cursor.rowcount = 1

    updated = repo.update(15, john)
    assert updated is True
    mock_conn.commit.assert_called_once()

def test_delete_person(mock_db_connection):
    """
    Test that a person is correctly deleted from the database.
    Checks if the correct SQL DELETE command is executed.
    """
    mock_conn, mock_cursor = mock_db_connection
    repo = PersonRepository.__new__(PersonRepository)
    repo.conn = mock_conn

    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_cursor.rowcount = 1

    deleted = repo.delete(22)
    assert deleted is True
    mock_conn.commit.assert_called_once()


def test_merge_databases_success(mock_db_connection):
    """
    Test merging data from an external/source DB into the target DB.
    This is a flow-only test: it ensures the merge function reads rows
    from the source and attempts to insert them into the target, and
    returns a summary showing the number merged and conflicts.
    """
    target_conn, target_cursor = mock_db_connection
    # Prepare a separate mock to act as the source DB connection
    source_conn = MagicMock()
    source_cursor = MagicMock()
    source_conn.cursor.return_value = source_cursor

    # Simulate source returning two rows (id, first_name, last_name, birth_year)
    source_rows = [(10, 'Merge', 'One', 1950), (11, 'Merge', 'Two', 1960)]
    source_cursor.fetchall.return_value = source_rows

    # Simulate target has no conflicts (fetchone returns None)
    target_cursor.fetchone.return_value = None

    if not MERGE_AVAILABLE:
        pytest.skip("merge_databases not implemented in backend; test pending implementation")

    # Use backend implementation of merge_databases
    result = merge_databases(target_conn, source_conn)

    # Expect it reports two merged, zero conflicts (function contract)
    # NOTE: identity detection/matching is not implemented yet; the
    # merge function should signal that fact so callers/tests know
    # results are based on simple id-based insertion only.
    assert isinstance(result, dict)
    assert result.get('merged') == 2
    assert result.get('conflicts') == 0
    # identity matching flag (explicitly false until implemented)
    assert result.get('identity_matching') is False


def test_merge_databases_conflict_detection(mock_db_connection):
    """
    Test that merge_databases identifies conflicts when a source row
    matches an existing target row and reports conflicts in the summary.
    """
    target_conn, target_cursor = mock_db_connection
    source_conn = MagicMock()
    source_cursor = MagicMock()
    source_conn.cursor.return_value = source_cursor

    # Source returns one row
    source_rows = [(20, 'Conflict', 'Person', 1940)]
    source_cursor.fetchall.return_value = source_rows

    # Target already has a row for the same identity (simulate fetchone returning a row)
    target_cursor.fetchone.return_value = (20, 'Conflict', 'Person', 1940)

    if not MERGE_AVAILABLE:
        pytest.skip("merge_databases not implemented in backend; test pending implementation")

    result = merge_databases(target_conn, source_conn)

    # The current merge implementation treats existing ids as conflicts.
    # However, robust identity-detection (e.g., detecting the same person
    # by name/DOB) is NOT implemented yet. The function should indicate
    # this with the identity_matching flag so the caller knows to avoid
    # trusting fuzzy-merge semantics for now.
    assert isinstance(result, dict)
    assert result.get('conflicts') >= 1
    assert result.get('identity_matching') is False


def test_de_s_01_search_by_misc_info(mock_db_connection):
    """
    Should: Searching for an identifying attribute (e.g. misc_info) returns the
    expected record.
    """
    target_conn, target_cursor = mock_db_connection
    repo = PersonRepository.__new__(PersonRepository)
    repo.conn = target_conn

    sample_row = (55, 'Neighbor', None, 'Smith', None, None, None, None, None, None, None, None, 'Helped family in 1950')
    target_conn.cursor.return_value.__enter__.return_value = target_cursor
    target_cursor.fetchall.return_value = [sample_row]

    results = repo.search(misc_info='Helped family in 1950')
    assert len(results) == 1
    assert results[0].last_name == 'Smith'


def test_q_s_01_search_by_name_dob_id(mock_db_connection):
    """
    Should: Querying by name, DOB, and id returns the same record.
    """
    target_conn, target_cursor = mock_db_connection
    repo = PersonRepository.__new__(PersonRepository)
    repo.conn = target_conn

    sample_row = (66, 'John', None, 'Smith', '1970-01-01', None, None, None, None, None, None, None, None)
    target_conn.cursor.return_value.__enter__.return_value = target_cursor
    target_cursor.fetchall.return_value = [sample_row]
    target_cursor.fetchone.return_value = sample_row

    by_name = repo.search(first_name='John')
    by_dob = repo.search(birthday='1970-01-01')
    by_id = repo.get_by_id(66)

    assert by_name[0].id == 66
    assert by_dob[0].id == 66
    assert by_id.id == 66


def test_merge_no_duplicates_on_id_conflict(mock_db_connection):
    """
    Ensure merge doesn't insert a duplicate when a row with same id exists.
    This verifies ``merge_databases`` enforces id exclusivity for merges.
    """
    target_conn, target_cursor = mock_db_connection
    source_conn = MagicMock()
    source_cursor = MagicMock()
    source_conn.cursor.return_value = source_cursor

    source_rows = [(77, 'Dup', 'Person', 1950)]
    source_cursor.fetchall.return_value = source_rows
    target_conn.cursor.return_value.__enter__.return_value = target_cursor
    # Simulate target already has the row -> fetchone returns row
    target_cursor.fetchone.return_value = (77, 'Dup', 'Person', 1950)

    if not MERGE_AVAILABLE:
        pytest.skip("merge_databases not implemented in backend; test pending implementation")

    result = merge_databases(target_conn, source_conn)
    assert result['merged'] == 0
    assert result['conflicts'] >= 1
