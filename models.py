"""
Database models and utilities for MoodNote application
"""

import os
import bcrypt
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from bson import ObjectId
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import logging
from config import Config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MongoDB:
    """MongoDB connection and utilities"""
    
    def __init__(self):
        """Initialize MongoDB connection"""
        try:
            self.client = MongoClient(
                Config.MONGODB_URI,
                serverSelectionTimeoutMS=5000,
                maxPoolSize=50,
                retryWrites=True
            )
            
            # Test connection
            self.client.admin.command('ping')
            logger.info("Successfully connected to MongoDB")
            
            # Get database and collections
            self.db = self.client[Config.DATABASE_NAME]
            self.users = self.db[Config.USERS_COLLECTION]
            self.notes = self.db[Config.NOTES_COLLECTION]
            self.mood_analyses = self.db[Config.MOOD_ANALYSES_COLLECTION]
            self.recommendations = self.db[Config.RECOMMENDATIONS_COLLECTION]
            self.chat_history = self.db[Config.CHAT_HISTORY_COLLECTION]
            
            # Create indexes if they don't exist
            self._create_indexes()
            
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Database initialization error: {str(e)}")
            raise
    
    def _create_indexes(self):
        """Create database indexes for optimal performance"""
        try:
            # Users collection indexes
            self.users.create_index("email", unique=True)
            self.users.create_index("created_at")
            
            # Notes collection indexes
            self.notes.create_index([("user_id", 1), ("created_at", -1)])
            self.notes.create_index("mood_score")
            self.notes.create_index("tags")
            
            # Mood analyses collection indexes
            self.mood_analyses.create_index([("user_id", 1), ("created_at", -1)])
            self.mood_analyses.create_index("sentiment")
            self.mood_analyses.create_index("note_id")
            
            # Chat history indexes
            self.chat_history.create_index([("user_id", 1), ("timestamp", -1)])
            
            logger.info("Database indexes created successfully")
            
        except Exception as e:
            logger.error(f"Index creation error: {str(e)}")
    
    def close_connection(self):
        """Close database connection"""
        if hasattr(self, 'client'):
            self.client.close()
            logger.info("Database connection closed")


class BaseModel:
    """Base model class with common functionality"""
    
    def __init__(self):
        self.created_at = datetime.now(timezone.utc)
        self.updated_at = datetime.now(timezone.utc)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        result = {}
        for key, value in self.__dict__.items():
            if isinstance(value, datetime):
                result[key] = value
            elif isinstance(value, ObjectId):
                result[key] = str(value)
            else:
                result[key] = value
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Create model instance from dictionary"""
        instance = cls.__new__(cls)
        for key, value in data.items():
            if key == '_id':
                setattr(instance, 'id', str(value))
            else:
                setattr(instance, key, value)
        return instance
    
    def update_timestamp(self):
        """Update the updated_at timestamp"""
        self.updated_at = datetime.now(timezone.utc)


class User(BaseModel):
    """User model"""
    
    def __init__(self, email: str, name: str, password: str, **kwargs):
        super().__init__()
        self.email = email.lower().strip()
        self.name = name.strip()
        self.password_hash = self._hash_password(password)
        self.is_active = kwargs.get('is_active', True)
        self.preferences = kwargs.get('preferences', {})
        self.last_login = kwargs.get('last_login')
        self.timezone = kwargs.get('timezone', 'UTC')
        self.mood_tracking_enabled = kwargs.get('mood_tracking_enabled', True)
        
        # Privacy settings
        self.privacy_settings = kwargs.get('privacy_settings', {
            'data_retention_days': 365,
            'share_anonymous_data': False,
            'crisis_detection_enabled': True
        })
        
        # Statistics
        self.stats = kwargs.get('stats', {
            'total_notes': 0,
            'total_mood_analyses': 0,
            'streak_days': 0,
            'last_note_date': None
        })
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def check_password(self, password: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(
            password.encode('utf-8'), 
            self.password_hash.encode('utf-8')
        )
    
    def update_password(self, new_password: str):
        """Update user password"""
        self.password_hash = self._hash_password(new_password)
        self.update_timestamp()
    
    def increment_note_count(self):
        """Increment user's note count"""
        self.stats['total_notes'] += 1
        self.stats['last_note_date'] = datetime.now(timezone.utc)
        self.update_timestamp()
    
    def update_streak(self, current_date: datetime):
        """Update user's streak count"""
        last_note = self.stats.get('last_note_date')
        if last_note:
            days_diff = (current_date.date() - last_note.date()).days
            if days_diff == 1:
                self.stats['streak_days'] += 1
            elif days_diff > 1:
                self.stats['streak_days'] = 1
        else:
            self.stats['streak_days'] = 1
        
        self.update_timestamp()


class Note(BaseModel):
    """Note/Journal entry model"""
    
    def __init__(self, user_id: str, content: str, **kwargs):
        super().__init__()
        self.user_id = user_id
        self.title = kwargs.get('title', '')
        self.content = content
        self.tags = kwargs.get('tags', [])
        self.mood_score = kwargs.get('mood_score', 0.0)
        self.emotions = kwargs.get('emotions', {})
        self.is_private = kwargs.get('is_private', True)
        self.encrypted = kwargs.get('encrypted', False)
        self.word_count = len(content.split()) if content else 0
        
        # Metadata
        self.metadata = kwargs.get('metadata', {
            'location': None,
            'weather': None,
            'activity': None
        })
        
        # Analysis flags
        self.analysis_completed = kwargs.get('analysis_completed', False)
        self.crisis_indicators = kwargs.get('crisis_indicators', [])
    
    def add_tag(self, tag: str):
        """Add a tag to the note"""
        tag = tag.strip().lower()
        if tag and tag not in self.tags:
            self.tags.append(tag)
            self.update_timestamp()
    
    def remove_tag(self, tag: str):
        """Remove a tag from the note"""
        tag = tag.strip().lower()
        if tag in self.tags:
            self.tags.remove(tag)
            self.update_timestamp()
    
    def update_content(self, new_content: str):
        """Update note content"""
        self.content = new_content
        self.word_count = len(new_content.split()) if new_content else 0
        self.analysis_completed = False
        self.update_timestamp()


class MoodAnalysis(BaseModel):
    """Mood analysis model"""
    
    def __init__(self, user_id: str, note_id: str, **kwargs):
        super().__init__()
        self.user_id = user_id
        self.note_id = note_id
        self.sentiment = kwargs.get('sentiment', 'neutral')
        self.sentiment_score = kwargs.get('sentiment_score', 0.0)
        self.confidence = kwargs.get('confidence', 0.0)
        
        # Emotions with scores
        self.emotions = kwargs.get('emotions', {
            'joy': 0.0,
            'sadness': 0.0,
            'anger': 0.0,
            'fear': 0.0,
            'surprise': 0.0,
            'disgust': 0.0
        })
        
        # Keywords and phrases
        self.keywords = kwargs.get('keywords', [])
        self.key_phrases = kwargs.get('key_phrases', [])
        
        # Analysis metadata
        self.model_version = kwargs.get('model_version', '1.0')
        self.processing_time = kwargs.get('processing_time', 0.0)
        
        # Crisis detection
        self.crisis_indicators = kwargs.get('crisis_indicators', [])
        self.crisis_score = kwargs.get('crisis_score', 0.0)
    
    def get_dominant_emotion(self) -> str:
        """Get the emotion with highest score"""
        if not self.emotions:
            return 'neutral'
        return max(self.emotions, key=self.emotions.get)
    
    def is_positive_sentiment(self) -> bool:
        """Check if sentiment is positive"""
        return self.sentiment_score > 0.1
    
    def is_negative_sentiment(self) -> bool:
        """Check if sentiment is negative"""
        return self.sentiment_score < -0.1
    
    def requires_intervention(self) -> bool:
        """Check if mood indicates need for intervention"""
        return (
            self.crisis_score > 0.7 or 
            self.sentiment_score < -0.8 or
            len(self.crisis_indicators) > 2
        )


class Recommendation(BaseModel):
    """Recommendation model"""
    
    def __init__(self, user_id: str, **kwargs):
        super().__init__()
        self.user_id = user_id
        self.category = kwargs.get('category', 'general')
        self.title = kwargs.get('title', '')
        self.description = kwargs.get('description', '')
        self.type = kwargs.get('type', 'activity')  # activity, resource, exercise
        self.priority = kwargs.get('priority', 'medium')  # low, medium, high
        self.estimated_duration = kwargs.get('estimated_duration', '5-10 minutes')
        
        # Personalization
        self.mood_triggers = kwargs.get('mood_triggers', [])
        self.effectiveness_score = kwargs.get('effectiveness_score', 0.0)
        
        # Interaction tracking
        self.views = kwargs.get('views', 0)
        self.completed = kwargs.get('completed', False)
        self.user_rating = kwargs.get('user_rating', None)
        self.last_shown = kwargs.get('last_shown', None)
        
        # Content
        self.content = kwargs.get('content', {
            'instructions': [],
            'resources': [],
            'tips': []
        })
    
    def mark_as_viewed(self):
        """Mark recommendation as viewed"""
        self.views += 1
        self.last_shown = datetime.now(timezone.utc)
        self.update_timestamp()
    
    def mark_as_completed(self):
        """Mark recommendation as completed"""
        self.completed = True
        self.update_timestamp()
    
    def add_user_rating(self, rating: int):
        """Add user rating (1-5 scale)"""
        if 1 <= rating <= 5:
            self.user_rating = rating
            self.update_timestamp()


class ChatMessage(BaseModel):
    """Chat message model for AI conversations"""
    
    def __init__(self, user_id: str, message: str, sender: str, **kwargs):
        super().__init__()
        self.user_id = user_id
        self.message = message
        self.sender = sender  # 'user' or 'ai'
        self.session_id = kwargs.get('session_id', '')
        self.timestamp = datetime.now(timezone.utc)
        
        # Message metadata
        self.message_type = kwargs.get('message_type', 'text')  # text, recommendation, crisis_alert
        self.mood_context = kwargs.get('mood_context', {})
        self.response_time = kwargs.get('response_time', 0.0)
        
        # AI specific fields
        if sender == 'ai':
            self.confidence = kwargs.get('confidence', 0.0)
            self.intent_recognized = kwargs.get('intent_recognized', '')
            self.recommendations_triggered = kwargs.get('recommendations_triggered', [])


class UserSession(BaseModel):
    """User session model for tracking app usage"""
    
    def __init__(self, user_id: str, **kwargs):
        super().__init__()
        self.user_id = user_id
        self.session_id = kwargs.get('session_id', '')
        self.start_time = datetime.now(timezone.utc)
        self.end_time = kwargs.get('end_time', None)
        self.duration_seconds = kwargs.get('duration_seconds', 0)
        
        # Session activities
        self.activities = kwargs.get('activities', [])
        self.notes_created = kwargs.get('notes_created', 0)
        self.chat_messages = kwargs.get('chat_messages', 0)
        self.recommendations_viewed = kwargs.get('recommendations_viewed', 0)
        
        # Device and location info
        self.device_info = kwargs.get('device_info', {})
        self.ip_address = kwargs.get('ip_address', '')
        self.user_agent = kwargs.get('user_agent', '')
    
    def end_session(self):
        """End the session and calculate duration"""
        self.end_time = datetime.now(timezone.utc)
        if self.start_time:
            self.duration_seconds = int((self.end_time - self.start_time).total_seconds())
        self.update_timestamp()
    
    def add_activity(self, activity: str, details: Dict = None):
        """Add an activity to the session"""
        self.activities.append({
            'timestamp': datetime.now(timezone.utc),
            'activity': activity,
            'details': details or {}
        })
        self.update_timestamp()


# Database initialization function
def init_database():
    """Initialize database with sample data and configurations"""
    try:
        db = MongoDB()
        
        # Create sample recommendations
        sample_recommendations = [
            {
                'category': 'meditation',
                'title': 'Deep Breathing Exercise',
                'description': 'A simple 4-7-8 breathing technique to reduce anxiety',
                'type': 'exercise',
                'priority': 'high',
                'mood_triggers': ['anxious', 'stressed'],
                'content': {
                    'instructions': [
                        'Sit comfortably with your back straight',
                        'Exhale completely through your mouth',
                        'Inhale through nose for 4 counts',
                        'Hold breath for 7 counts',
                        'Exhale through mouth for 8 counts',
                        'Repeat 3-4 times'
                    ],
                    'tips': [
                        'Practice in a quiet environment',
                        'Focus on counting to maintain concentration',
                        'Don\'t worry if you feel lightheaded at first'
                    ]
                }
            },
            {
                'category': 'physical',
                'title': '5-Minute Stretching Routine',
                'description': 'Quick stretches to release tension and improve mood',
                'type': 'activity',
                'priority': 'medium',
                'mood_triggers': ['tense', 'tired'],
                'content': {
                    'instructions': [
                        'Neck rolls - 5 each direction',
                        'Shoulder shrugs - 10 repetitions',
                        'Cat-cow stretches - 8 repetitions',
                        'Standing forward fold - hold 30 seconds',
                        'Gentle spinal twist - 30 seconds each side'
                    ]
                }
            }
        ]
        
        # Insert sample data if collections are empty
        if db.recommendations.count_documents({}) == 0:
            for rec_data in sample_recommendations:
                rec = Recommendation(user_id='sample', **rec_data)
                db.recommendations.insert_one(rec.to_dict())
        
        logger.info("Database initialized with sample data")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        raise


if __name__ == "__main__":
    # Test database connection and models
    try:
        db = MongoDB()
        print("Database connection successful!")
        
        # Test user creation
        user = User(
            email="test@example.com",
            name="Test User",
            password="testpassword123"
        )
        print("User model created successfully!")
        print(f"User dict: {user.to_dict()}")
        
        db.close_connection()
        
    except Exception as e:
        print(f"Error: {str(e)}")