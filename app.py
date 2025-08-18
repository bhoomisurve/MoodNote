"""
MoodNote - AI Mental Health Companion
Main Flask Application - Fixed for Port 8000

Author: Bhoomika Surve
Version: 1.0.0
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Import custom modules
from config import get_config
from models import MongoDB, User, Note, MoodAnalysis
# from mood_analyzer import MoodAnalyzer  # You'll need to create this
# from routes import api_bp  # You'll need to create this
# from utils.helpers import validate_input, sanitize_text
# from utils.encryption import encrypt_data, decrypt_data

# Load environment variables
load_dotenv()

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Get config based on environment
    config = get_config()
    app.config.from_object(config)
    
    # Initialize extensions
    CORS(app, origins=['http://localhost:8501', 'http://127.0.0.1:8501'])  # Allow Streamlit
    jwt = JWTManager(app)
    
    # Initialize database
    try:
        db = MongoDB()
        app.db = db
        print("Database connected successfully!")
    except Exception as e:
        print(f"Database connection failed: {e}")
        # Continue without DB for now
        app.db = None
    
    # Initialize AI components (when you have mood_analyzer.py)
    # mood_analyzer = MoodAnalyzer()
    # app.mood_analyzer = mood_analyzer
    
    return app

app = create_app()

# Basic helper functions (until you have utils/helpers.py)
def validate_input(value, input_type):
    """Basic validation"""
    if input_type == 'email':
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, value) is not None
    return True

def sanitize_text(text):
    """Basic sanitization"""
    if not text:
        return ""
    return text.strip()[:5000]  # Limit length

@app.route('/')
def index():
    """API info endpoint"""
    return jsonify({
        'message': 'MoodNote API v1.0',
        'status': 'running',
        'endpoints': {
            'auth': '/api/auth/login, /api/auth/register',
            'notes': '/api/notes',
            'analytics': '/api/analytics/mood-trends',
            'chat': '/api/chat'
        }
    })

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0',
        'database': 'connected' if app.db else 'disconnected'
    })

# Authentication endpoints
@app.route('/api/auth/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ['email', 'password', 'name']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
            
        # Sanitize input
        email = sanitize_text(data['email'].lower())
        name = sanitize_text(data['name'])
        password = data['password']
        
        # Validate email format
        if not validate_input(email, 'email'):
            return jsonify({'error': 'Invalid email format'}), 400
            
        if not app.db:
            return jsonify({'error': 'Database not available'}), 500
            
        # Check if user exists
        existing_user = app.db.users.find_one({'email': email})
        if existing_user:
            return jsonify({'error': 'User already exists'}), 409
            
        # Create new user
        user = User(email=email, name=name, password=password)
        user_id = app.db.users.insert_one(user.to_dict()).inserted_id
        
        # Generate JWT token
        access_token = create_access_token(
            identity=str(user_id),
            expires_delta=timedelta(days=30)
        )
        
        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'user': {
                'id': str(user_id),
                'name': name,
                'email': email
            }
        }), 201
        
    except Exception as e:
        print(f"Registration error: {str(e)}")
        return jsonify({'error': 'Registration failed'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        # Validate input
        if not all(field in data for field in ['email', 'password']):
            return jsonify({'error': 'Missing email or password'}), 400
            
        email = sanitize_text(data['email'].lower())
        password = data['password']
        
        if not app.db:
            return jsonify({'error': 'Database not available'}), 500
        
        # Find user
        user_data = app.db.users.find_one({'email': email})
        if not user_data:
            return jsonify({'error': 'Invalid credentials'}), 401
            
        # Verify password
        user = User.from_dict(user_data)
        if not user.check_password(password):
            return jsonify({'error': 'Invalid credentials'}), 401
            
        # Update last login
        app.db.users.update_one(
            {'_id': user_data['_id']},
            {'$set': {'last_login': datetime.utcnow()}}
        )
        
        # Generate JWT token
        access_token = create_access_token(
            identity=str(user_data['_id']),
            expires_delta=timedelta(days=30)
        )
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': {
                'id': str(user_data['_id']),
                'name': user.name,
                'email': user.email
            }
        }), 200
        
    except Exception as e:
        print(f"Login error: {str(e)}")
        return jsonify({'error': 'Login failed'}), 500

# Notes endpoints
@app.route('/api/notes', methods=['GET'])
@jwt_required()
def get_notes():
    """Get user's notes"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 10, type=int)
        
        if not app.db:
            return jsonify({'error': 'Database not available'}), 500
        
        # Calculate skip value
        skip = (page - 1) * limit
        
        # Get notes with pagination
        notes_cursor = app.db.notes.find(
            {'user_id': user_id}
        ).sort('created_at', -1).skip(skip).limit(limit)
        
        notes = []
        for note_data in notes_cursor:
            note = Note.from_dict(note_data)
            notes.append(note.to_dict())
            
        # Get total count
        total_notes = app.db.notes.count_documents({'user_id': user_id})
        
        return jsonify({
            'notes': notes,
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total_notes,
                'pages': (total_notes + limit - 1) // limit
            }
        }), 200
        
    except Exception as e:
        print(f"Get notes error: {str(e)}")
        return jsonify({'error': 'Failed to retrieve notes'}), 500

@app.route('/api/notes', methods=['POST'])
@jwt_required()
def create_note():
    """Create a new note"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate input
        if 'content' not in data or not data['content'].strip():
            return jsonify({'error': 'Note content is required'}), 400
            
        content = sanitize_text(data['content'])
        title = sanitize_text(data.get('title', ''))
        tags = data.get('tags', [])
        
        if not app.db:
            return jsonify({'error': 'Database not available'}), 500
        
        # Basic mood analysis (replace with actual mood_analyzer when available)
        mood_score = 0.0  # Placeholder
        emotions = {'neutral': 1.0}  # Placeholder
        
        # Create note
        note = Note(
            user_id=user_id,
            title=title,
            content=content,
            tags=tags,
            mood_score=mood_score,
            emotions=emotions
        )
        
        # Save note
        note_id = app.db.notes.insert_one(note.to_dict()).inserted_id
        
        # Basic mood analysis data
        mood_analysis = {
            'sentiment': 'neutral',
            'sentiment_score': mood_score,
            'emotions': emotions,
            'keywords': []
        }
        
        # Save mood analysis
        mood_data = MoodAnalysis(
            user_id=user_id,
            note_id=str(note_id),
            sentiment=mood_analysis['sentiment'],
            sentiment_score=mood_analysis['sentiment_score'],
            emotions=mood_analysis['emotions'],
            keywords=mood_analysis['keywords']
        )
        app.db.mood_analyses.insert_one(mood_data.to_dict())
        
        # Basic recommendations
        recommendations = [
            {
                'title': 'Take a Deep Breath',
                'description': 'Try a 5-minute breathing exercise',
                'category': 'mindfulness'
            }
        ]
        
        response_data = {
            'message': 'Note created successfully',
            'note_id': str(note_id),
            'mood_analysis': mood_analysis,
            'recommendations': recommendations
        }
            
        return jsonify(response_data), 201
        
    except Exception as e:
        print(f"Create note error: {str(e)}")
        return jsonify({'error': 'Failed to create note'}), 500

@app.route('/api/analytics/mood-trends', methods=['GET'])
@jwt_required()
def get_mood_trends():
    """Get user's mood trends"""
    try:
        user_id = get_jwt_identity()
        days = request.args.get('days', 30, type=int)
        
        if not app.db:
            return jsonify({'error': 'Database not available'}), 500
        
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Aggregate mood data
        pipeline = [
            {
                '$match': {
                    'user_id': user_id,
                    'created_at': {'$gte': start_date, '$lte': end_date}
                }
            },
            {
                '$group': {
                    '_id': {
                        '$dateToString': {
                            'format': '%Y-%m-%d',
                            'date': '$created_at'
                        }
                    },
                    'avg_sentiment': {'$avg': '$sentiment_score'},
                    'count': {'$sum': 1}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        mood_trends = list(app.db.mood_analyses.aggregate(pipeline))
        
        return jsonify({
            'mood_trends': mood_trends,
            'date_range': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat(),
                'days': days
            }
        }), 200
        
    except Exception as e:
        print(f"Mood trends error: {str(e)}")
        return jsonify({'error': 'Failed to retrieve mood trends'}), 500

@app.route('/api/chat', methods=['POST'])
@jwt_required()
def chat_with_ai():
    """AI chatbot endpoint"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'message' not in data:
            return jsonify({'error': 'Message is required'}), 400
            
        user_message = sanitize_text(data['message'])
        
        # Simple AI response (replace with actual AI when available)
        ai_response = f"Thank you for sharing. I understand you mentioned: '{user_message[:50]}...'. How does that make you feel?"
        
        return jsonify({
            'response': ai_response,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        print(f"Chat error: {str(e)}")
        return jsonify({'error': 'Failed to generate response'}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(401)
def unauthorized(error):
    return jsonify({'error': 'Unauthorized access'}), 401

if __name__ == '__main__':
    # Run on port 8000 as requested
    app.run(
        host='0.0.0.0',
        port=8000,
        debug=True
    )