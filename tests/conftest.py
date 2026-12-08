# Where the fixtures - stuff that can be used by all tests in the suite unless specified otherwise.
# There's also other stuff like external pluging loading, hooks test root path, etc. We will get there when we get there I think.

import pytest
from src.data.database_manager import DatabaseManager
from unittest.mock import MagicMock

from src.extractor.youtube_extractor import YoutubeExtractor
from src.extractor.base_extractor import BaseExtractor

@pytest.fixture
def mock_youtube_client():
    """Provides a fresh MagicMock pretending to be the Google YouTube API client."""
    return MagicMock()


@pytest.fixture
def ytb_extractor(mock_youtube_client):
    """Provides a YoutubeExtractor injected with the mocked client."""
    return YoutubeExtractor(youtube_client=mock_youtube_client)


# Weird (I suppose not weird to more knowledgeable people than me) thing, pytest uses
# dependency injection via matching the exact parameter name in the test signature to the @pytest.fixture 
# function name. I suppose I could only understand it once I read the source code of pytest that did that thing (I know
# pytest doc mentions that behaviour in the fixture section)
@pytest.fixture(scope="session")
def db_manager():
    """
    Creates all them tables on the running Postgres testing container.
    The port is specified in the corresponding docker-compose file
    Runs only once per test session
    """
    
    # Fun behaviour: pytest will treat the fixture with yield as a two-phase lifescycle.
    # Everything before yield is treated as a setup, and everything after is treated as a teardown.
    # With the scope parameter in the decorator, this means Pytest will run everything before yield
    # as part of test suite initialization, then execute the rest after all tests are done.
    manager = DatabaseManager(env_path=".env.test", echo=False)
    manager.initialize_tables()
    yield manager  # Generator so that when calling this thing again after yielding, 
                   # this will delete the tables and subsequently close the db manager instance
    
    # Cleans up tables when all tests finish.
    manager.delete_tables()
    manager.close()


@pytest.fixture
def mock_extractor():
    """Provides a mock BaseExtractor whose extract_everything() return value we imitate off the real thing.
    """
    # Provided specification to constraint the stuff we can create 
    # (Easier to mock rather than having to refer to the implementation back-and-forth to implement it)
    return MagicMock(spec=BaseExtractor)


@pytest.fixture(scope="function")
def ingest_db_manager(db_manager: DatabaseManager):
    """Fixture specifically for testing ingestion pipeline.
    Reasoning: 
        IngestionPipeline object actually commits the result into the database persistently after getting out of the with block 
        due to how DatabaseManager implement session_scope().
        If using only the below session fixture - that only serves to rollback
        the uncommited changes in non-persistent memory - this can lead to cross-data contamination.
        This fixture is created specifically for testing that class, deleting and re-initializing tables
        for every method that invokes it.
    """
    # Yield first to separate the phase.
    # Since we know db_manager fixture is activated first due to the scope="ses", the tables are guaranteed to 
    # be created before reaching the test for ingestion pipeline.
    yield db_manager
    db_manager.delete_tables()
    db_manager.initialize_tables()


@pytest.fixture
def session(db_manager: DatabaseManager):
    """Provides a fresh transactional session for each individual test,
        and rolls back changes after the test finishes to prevent cross-test data contamination.

    Args:
        db_manager (DatabaseManager): Database Manager
    """
    session = db_manager.session_factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        # session_scope will auto close upon exiting the with statement.