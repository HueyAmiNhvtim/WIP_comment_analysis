from unittest.mock import MagicMock, patch
from src.ingestion_pipeline.ingestion_pipeline import IngestionPipeline, Initialize
from src.data.database_manager import DatabaseManager

class TestIngestionPipeline:
    def test_ingest_video_success(self, ingest_db_manager: DatabaseManager, mock_extractor: MagicMock):
        """Extracted data from a non livestream video is persisted across all relevant tables with valid foreign keys.
        """
        pass
    
    def test_ingest_full_livestream_success(self):
        """Extracted data from a livestream is persisted across all relevant tables with valid foreign keys
        """
        pass
    
    def test_ingest_idempotent_rescrape(self):
        """Re-ingesting the same video/livestream only updates the stats and inserts ONLY newly added comments/chats
        """
        pass
    
    def test_ingest_missing_video_returns_zeros(self):
        """If extractor finds no video, nothing should be written to the database
        """
        pass
    
    def test_ingest_rolls_back_atomically_on_error(self):
        """If sth crashes mid-transaction (i.e: livechat extraction for example)
        , all relevant talbes must all roll back.
        """
        pass
    
    