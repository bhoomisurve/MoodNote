"""
Configuration settings for MoodNote application
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    FLASK_ENV = os.environ.get('FLASK_ENV', 'production')
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET') or 'jwt-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=30)
    JWT_ALGORITHM = 'HS256'
    
    # Database Configuration
    MONGODB_URI = os.environ.get('MONGODB_URI') or 'mongodb://localhost:27017/moodnote'
    DATABASE_NAME = 'moodnote'
    
    # Collections
    USERS_COLLECTION = 'users'
    NOTES_COLLECTION = 'notes'
    MOOD_ANALYSES_COLLECTION = 'mood_analyses'
    RECOMMENDATIONS_COLLECTION = 'recommendations'
    CHAT_HISTORY_COLLECTION = 'chat_history'
    
    # AI/ML Configuration
    HUGGINGFACE_API_KEY = os.environ.get('HUGGINGFACE_API_KEY')
    SENTIMENT_MODEL = 'cardiffnlp/twitter-roberta-base-sentiment-latest'
    EMOTION_MODEL = 'j-hartmann/emotion-english-distilroberta-base'
    
    # Model cache directory
    MODEL_CACHE_DIR = os.environ.get('MODEL_CACHE_DIR', './models_cache')
    
    # Security Configuration
    ENCRYPT_NOTES = os.environ.get('ENCRYPT_NOTES', 'True').lower() == 'true'
    ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY') or 'default-encryption-key-change-me'
    
    # CORS Configuration
    ALLOWED_ORIGINS = os.environ.get('ALLOWED_ORIGINS', '*').split(',')
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS = int(os.environ.get('RATE_LIMIT_REQUESTS', '100'))
    RATE_LIMIT_WINDOW = int(os.environ.get('RATE_LIMIT_WINDOW', '3600'))  # 1 hour
    
    # Crisis Detection
    CRISIS_KEYWORDS = [
        'suicide', 'kill myself', 'end my life', 'want to die', 'hurt myself',
        'self harm', 'cutting', 'overdose', 'hopeless', 'worthless',
        'no point living', 'better off dead', 'can\'t go on'
    ]
    
    CRISIS_HELPLINES = {
        'US': {
            'name': 'National Suicide Prevention Lifeline',
            'number': '988',
            'url': 'https://suicidepreventionlifeline.org'
        },
        'UK': {
            'name': 'Samaritans',
            'number': '116 123',
            'url': 'https://www.samaritans.org'
        },
        'GLOBAL': {
            'name': 'Crisis Text Line',
            'number': 'Text HOME to 741741',
            'url': 'https://www.crisistextline.org'
        }
    }
    
    # Recommendation Categories
    RECOMMENDATION_CATEGORIES = {
        'meditation': {
            'title': 'Mindfulness & Meditation',
            'activities': [
                'Deep breathing exercises (4-7-8 technique)',
                'Progressive muscle relaxation',
                'Guided meditation (10-15 minutes)',
                'Body scan meditation',
                'Mindful walking'
            ]
        },
        'physical': {
            'title': 'Physical Wellness',
            'activities': [
                'Light stretching or yoga',
                '10-minute walk outside',
                'Dance to favorite music',
                'Simple cardio exercises',
                'Nature photography walk'
            ]
        },
        'creative': {
            'title': 'Creative Expression',
            'activities': [
                'Journaling prompts',
                'Drawing or sketching',
                'Creative writing',
                'Music listening or creation',
                'Craft projects'
            ]
        },
        'social': {
            'title': 'Social Connection',
            'activities': [
                'Call or text a friend',
                'Write a gratitude letter',
                'Join an online community',
                'Video call with loved ones',
                'Volunteer opportunities'
            ]
        },
        'learning': {
            'title': 'Learning & Growth',
            'activities': [
                'Read an inspiring article',
                'Watch educational videos',
                'Practice a new skill',
                'Listen to podcasts',
                'Online courses'
            ]
        }
    }
    
    # Mood Scoring
    SENTIMENT_THRESHOLDS = {
        'very_positive': 0.6,
        'positive': 0.2,
        'neutral': 0.0,
        'negative': -0.2,
        'very_negative': -0.6
    }
    
    # App Configuration
    MAX_NOTE_LENGTH = 5000
    MAX_NOTES_PER_DAY = 50
    MAX_CHAT_MESSAGES_PER_DAY = 100
    
    # Pagination
    DEFAULT_PAGE_SIZE = 10
    MAX_PAGE_SIZE = 50
    
    # File Upload (for future features)
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'docx'}
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'moodnote.log')
    
    # External APIs
    CRISIS_HELPLINE_API = os.environ.get('CRISIS_HELPLINE_API')
    WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY')
    
    # Email Configuration (for notifications)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', '587'))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER')
    
    # Analytics
    ENABLE_ANALYTICS = os.environ.get('ENABLE_ANALYTICS', 'True').lower() == 'true'
    ANALYTICS_RETENTION_DAYS = int(os.environ.get('ANALYTICS_RETENTION_DAYS', '365'))


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'
    MONGODB_URI = os.environ.get('')

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'
    
    # Enhanced security for production
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    MONGODB_URI = os.environ.get('TEST_MONGODB_URI') or 'mongodb://localhost:27017/moodnote_test'
    WTF_CSRF_ENABLED = False


# Configuration dictionary
config_dict = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}

def get_config():
    """Get configuration based on environment"""
    env = os.environ.get('FLASK_ENV', 'production')
    return config_dict.get(env, ProductionConfig)