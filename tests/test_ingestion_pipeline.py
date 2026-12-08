from unittest.mock import MagicMock, patch
from src.ingestion_pipeline.ingestion_pipeline import IngestionPipeline
from src.data.database_manager import DatabaseManager

from src.data.user_repository import UserRepository
from src.data.comment_repository import CommentRepository
from src.data.livechat_repository import LivechatRepository
from src.data.video_repository import VideoRepository

from datetime import datetime, timezone



class TestIngestionPipeline:
    def test_ingest_video_success(self, ingest_db_manager: DatabaseManager, mock_extractor: MagicMock):
        """Extracted data from a non livestream video is persisted across all relevant tables with valid foreign keys.
        """
        pass
    
    def test_ingest_full_livestream_success(self, ingest_db_manager: DatabaseManager, mock_extractor: MagicMock):
        """Extracted data from a livestream is persisted across all relevant tables with valid foreign keys
        """
        now = datetime.now(tz=timezone.utc)
        mock_extractor.extract_everything.return_value = {
            "video": {
                "platform_video_id": "ytb_pipe_vid_1",
                "title": "Pipeline Integration Stream",
                "published_at": now,
                "view_count": 5000,
                "comment_count": 2,
                "livechat_count": 1,
                "is_livestream": True,
                "platform_owner_ids": ["ytb_owner_1"],
            },
            "comments": [
                {
                    "platform_comment_id": "ytb_comm_1",
                    "published_at": now,
                    "text": "First post-stream comment!",
                    "platform_user_id": "ytb_owner_1",  # Owner also commented
                },
                {
                    "platform_comment_id": "ytb_comm_2",
                    "published_at": now,
                    "text": "Great stream!",
                    "platform_user_id": "ytb_viewer_1",
                },
            ],
            "livechats": [
                {
                    "platform_comment_id": "ytb_chat_1",
                    "published_at": now,
                    "text": "Live chat message!",
                    "platform_user_id": "ytb_viewer_2",
                }
            ],
            "users": {"ytb_owner_1", "ytb_viewer_1", "ytb_viewer_2"},
        }
        
        pipeline = IngestionPipeline(db_manager=ingest_db_manager, extractor=mock_extractor)
        summary = pipeline.ingest(video_id="pipe_vid_1")

        assert summary == {
            "updated_users_total": 3,
            "new_comments": 2,
            "new_livechats": 1,
        }

        # Verify actual committed rows in PostgreSQL using a fresh session
        # We don't have to test whether all columns values are filled because that is already taken care of in the
        # test_repo.py file
        with ingest_db_manager.session_scope() as session:
            users = UserRepository(session).get_by_all()
            videos = VideoRepository(session).get_by(platform_video_id="ytb_pipe_vid_1")
            comments = CommentRepository(session).get_by_all()
            livechats = LivechatRepository(session).get_by_all()

            assert len(users) == 3
            assert len(videos) == 1
            video = videos[0]
            assert video.title == "Pipeline Integration Stream"
            # Verify M2M videos_users junction link
            assert [u.platform_user_id for u in video.users] == ["ytb_owner_1"]

            assert len(comments) == 2
            assert {c.platform_comment_id for c in comments} == {"ytb_comm_1", "ytb_comm_2"}
            assert all(c.video_id == video.id for c in comments)

            assert len(livechats) == 1
            assert livechats[0].platform_comment_id == "ytb_chat_1"
            assert livechats[0].video_id == video.id
    
    def test_ingest_idempotent_rescrape(self):
        """Re-ingesting the same video/livestream only updates the stats and inserts ONLY newly added comments/chats
        """
        pass
    
    def test_ingest_different_videos_containing_users(self):
        """Ingesting different videos sharing some users (either the users commenting under multiple videos or owning or both)
        and ensures that that user exists ONLY ONCE in the user database
        """
        pass
    
    def test_ingest_update_livestream_stat(self):
        """Ingesting the same livestream again will not lead the extractor to extract the livestream comment again.
            + the livestream mutable stat being updated.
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
    
    