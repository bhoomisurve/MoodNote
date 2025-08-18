"""
API Routes Blueprint for MoodNote application
Contains all API endpoints for the application
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
from datetime import datetime, timedelta
import logging
from bson import ObjectId
from typing import Dict, List, Any

from models import User, Note, MoodAnalysis, Recommendation, ChatMessage
from utils.helpers import sanitize_text, validate_input, paginate_results, create_error_response, create_success_response
from utils.encryption import encrypt_data, decrypt_data

# Create blueprint
api_bp = Blueprint('api', __name__)
logger = logging.getLogger(__name__)

# Error handlers
@api_bp.errorhandler(400)
def bad_request(error):
    return jsonify(create_error_response("Bad request", "BAD_REQUEST")), 400

@api_bp.errorhandler(401)
def unauthorized(error):
    return jsonify(create_error_response("Unauthorized access", "UNAUTHORIZED")), 401

@api_bp.errorhandler(404)
def not_found(error):
    return jsonify(create_error_response("Resource not found", "NOT_FOUND")), 404

@api_bp.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify(create_error_response("Internal server error", "INTERNAL_ERROR")), 500

# Authentication endpoints
@api_bp.route('/auth/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'name']
        if not all(field in data for field in required_fields):
            return jsonify(create_error_response("Missing required fields", "MISSING_FIELDS")), 400
        
        # Sanitize and validate input
        email = sanitize_text(data['email'].lower())
        name = sanitize_text(data['name'])
        password = data['password']
        
        if not validate_input(email, 'email'):
            return jsonify(create_error_response("Invalid email format", "INVALID_EMAIL")), 400
        
        if not validate_input(password, 'password'):
            return jsonify(create_error_response("Password must be at least 8 characters with uppercase, lowercase, and number", "WEAK_PASSWORD")), 400
        
        # Check if user exists
        existing_user = current_app.db.users.find_one({'email': email})
        if existing_user:
            return jsonify(create_error_response("User already exists", "USER_EXISTS")), 409
        
        # Create new user
        user = User(email=email, name=name, password=password)
        user_id = current_app.db.users.insert_one(user.to_dict()).inserted_id
        
        # Generate JWT token
        access_token = create_access_token(
            identity=str(user_id),
            expires_delta=timedelta(days=30)
        )
        
        return jsonify(create_success_response({
            'access_token': access_token,
            'user': {
                'id': str(user_id),
                'name': name,
                'email': email
            }
        }, "User registered successfully")), 201
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return jsonify(create_error_response("Registration failed", "REGISTRATION_ERROR")), 500

@api_bp.route('/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not all(field in data for field in ['email', 'password']):
            return jsonify(create_error_response("Missing email or password", "MISSING_CREDENTIALS")), 400
        
        email = sanitize_text(data['email'].lower())
        password = data['password']
        
        # Find user
        user_data = current_app.db.users.find_one({'email': email})
        if not user_data:
            return jsonify(create_error_response("Invalid credentials", "INVALID_CREDENTIALS")), 401
        
        # Verify password
        user = User.from_dict(user_data)
        if not user.check_password(password):
            return jsonify(create_error_response("Invalid credentials", "INVALID_CREDENTIALS")), 401
        
        # Update last login
        current_app.db.users.update_one(
            {'_id': user_data['_id']},
            {'$set': {'last_login': datetime.utcnow()}}
        )
        
        # Generate JWT token
        access_token = create_access_token(
            identity=str(user_data['_id']),
            expires_delta=timedelta(days=30)
        )
        
        return jsonify(create_success_response({
            'access_token': access_token,
            'user': {
                'id': str(user_data['_id']),
                'name': user.name,
                'email': user.email
            }
        }, "Login successful")), 200
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify(create_error_response("Login failed", "LOGIN_ERROR")), 500

@api_bp.route('/auth/refresh', methods=['POST'])
@jwt_required()
def refresh_token():
    """Refresh JWT token"""
    try:
        user_id = get_jwt_identity()
        
        # Generate new token
        access_token = create_access_token(
            identity=user_id,
            expires_delta=timedelta(days=30)
        )
        
        return jsonify(create_success_response({
            'access_token': access_token
        }, "Token refreshed successfully")), 200
        
    except Exception as e:
        logger.error(f"Token refresh error: {str(e)}")
        return jsonify(create_error_response("Token refresh failed", "REFRESH_ERROR")), 500

# Notes endpoints
@api_bp.route('/notes', methods=['GET'])
@jwt_required()
def get_notes():
    """Get user's notes with pagination"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        limit = min(request.args.get('limit', 10, type=int), 50)  # Cap at 50
        search = request.args.get('search', '').strip()
        tag = request.args.get('tag', '').strip()
        
        # Build query
        query = {'user_id': user_id}
        
        if search:
            query['$or'] = [
                {'content': {'$regex': search, '$options': 'i'}},
                {'title': {'$regex': search, '$options': 'i'}}
            ]
        
        if tag:
            query['tags'] = tag
        
        # Calculate skip value
        skip = (page - 1) * limit
        
        # Get notes with pagination
        notes_cursor = current_app.db.notes.find(query).sort('created_at', -1).skip(skip).limit(limit)
        
        notes = []
        for note_data in notes_cursor:
            note = Note.from_dict(note_data)
            # Decrypt content if encrypted
            if note.encrypted and note.content:
                note.content = decrypt_data(note.content)
            if note.encrypted and note.title:
                note.title = decrypt_data(note.title)
            
            note_dict = note.to_dict()
            note_dict['id'] = str(note_data['_id'])
            notes.append(note_dict)
        
        # Get total count
        total_notes = current_app.db.notes.count_documents(query)
        
        return jsonify(create_success_response({
            'notes': notes,
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total_notes,
                'pages': (total_notes + limit - 1) // limit
            }
        })), 200
        
    except Exception as e:
        logger.error(f"Get notes error: {str(e)}")
        return jsonify(create_error_response("Failed to retrieve notes", "GET_NOTES_ERROR")), 500

@api_bp.route('/notes', methods=['POST'])
@jwt_required()
def create_note():
    """Create a new note with mood analysis"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate input
        if 'content' not in data or not data['content'].strip():
            return jsonify(create_error_response("Note content is required", "MISSING_CONTENT")), 400
        
        content = sanitize_text(data['content'])
        title = sanitize_text(data.get('title', ''))
        tags = [sanitize_text(tag) for tag in data.get('tags', []) if tag.strip()]
        
        # Validate content length
        if len(content) > 5000:
            return jsonify(create_error_response("Content too long (max 5000 characters)", "CONTENT_TOO_LONG")), 400
        
        # Analyze mood
        mood_analysis = current_app.mood_analyzer.analyze_text(content)
        
        # Encrypt content if required
        encrypted_content = encrypt_data(content) if current_app.config['ENCRYPT_NOTES'] else content
        encrypted_title = encrypt_data(title) if current_app.config['ENCRYPT_NOTES'] and title else title
        
        # Create note
        note = Note(
            user_id=user_id,
            title=encrypted_title,
            content=encrypted_content,
            tags=tags,
            mood_score=mood_analysis['sentiment_score'],
            emotions=mood_analysis['emotions'],
            encrypted=current_app.config['ENCRYPT_NOTES'],
            crisis_indicators=mood_analysis.get('crisis_indicators', [])
        )
        
        # Save note
        note_dict = note.to_dict()
        note_id = current_app.db.notes.insert_one(note_dict).inserted_id
        
        # Save mood analysis
        mood_data = MoodAnalysis(
            user_id=user_id,
            note_id=str(note_id),
            sentiment=mood_analysis['sentiment'],
            sentiment_score=mood_analysis['sentiment_score'],
            confidence=mood_analysis['confidence'],
            emotions=mood_analysis['emotions'],
            keywords=mood_analysis['keywords'],
            crisis_indicators=mood_analysis.get('crisis_indicators', []),
            crisis_score=mood_analysis.get('crisis_score', 0.0)
        )
        current_app.db.mood_analyses.insert_one(mood_data.to_dict())
        
        # Generate recommendations
        recommendations = current_app.mood_analyzer.get_recommendations(mood_analysis)
        
        # Check for crisis indicators
        crisis_detected = mood_analysis.get('crisis_detected', False)
        crisis_alert = None
        
        if crisis_detected:
            crisis_alert = {
                'detected': True,
                'message': 'We noticed you might be going through a difficult time. Please know that help is available.',
                'resources': current_app.mood_analyzer.get_crisis_resources()
            }
        
        # Update user stats
        current_app.db.users.update_one(
            {'_id': ObjectId(user_id)},
            {'$inc': {'stats.total_notes': 1}}
        )
        
        response_data = {
            'note_id': str(note_id),
            'mood_analysis': mood_analysis,
            'recommendations': recommendations
        }
        
        if crisis_alert:
            response_data['crisis_alert'] = crisis_alert
        
        return jsonify(create_success_response(response_data, "Note created successfully")), 201
        
    except Exception as e:
        logger.error(f"Create note error: {str(e)}")
        return jsonify(create_error_response("Failed to create note", "CREATE_NOTE_ERROR")), 500

@api_bp.route('/notes/<note_id>', methods=['GET'])
@jwt_required()
def get_note(note_id):
    """Get a specific note"""
    try:
        user_id = get_jwt_identity()
        
        # Validate note_id
        try:
            note_object_id = ObjectId(note_id)
        except:
            return jsonify(create_error_response("Invalid note ID", "INVALID_NOTE_ID")), 400
        
        # Find note
        note_data = current_app.db.notes.find_one({
            '_id': note_object_id,
            'user_id': user_id
        })
        
        if not note_data:
            return jsonify(create_error_response("Note not found", "NOTE_NOT_FOUND")), 404
        
        note = Note.from_dict(note_data)
        
        # Decrypt content if encrypted
        if note.encrypted and note.content:
            note.content = decrypt_data(note.content)
        if note.encrypted and note.title:
            note.title = decrypt_data(note.title)
        
        note_dict = note.to_dict()
        note_dict['id'] = str(note_data['_id'])
        
        return jsonify(create_success_response(note_dict)), 200
        
    except Exception as e:
        logger.error(f"Get note error: {str(e)}")
        return jsonify(create_error_response("Failed to retrieve note", "GET_NOTE_ERROR")), 500

@api_bp.route('/notes/<note_id>', methods=['PUT'])
@jwt_required()
def update_note(note_id):
    """Update a specific note"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate note_id
        try:
            note_object_id = ObjectId(note_id)
        except:
            return jsonify(create_error_response("Invalid note ID", "INVALID_NOTE_ID")), 400
        
        # Find existing note
        existing_note = current_app.db.notes.find_one({
            '_id': note_object_id,
            'user_id': user_id
        })
        
        if not existing_note:
            return jsonify(create_error_response("Note not found", "NOTE_NOT_FOUND")), 404
        
        # Prepare update data
        update_data = {
            'updated_at': datetime.utcnow()
        }
        
        if 'content' in data:
            content = sanitize_text(data['content'])
            if len(content) > 5000:
                return jsonify(create_error_response("Content too long", "CONTENT_TOO_LONG")), 400
            
            update_data['content'] = encrypt_data(content) if current_app.config['ENCRYPT_NOTES'] else content
            update_data['word_count'] = len(content.split())
            
            # Re-analyze mood if content changed
            mood_analysis = current_app.mood_analyzer.analyze_text(content)
            update_data['mood_score'] = mood_analysis['sentiment_score']
            update_data['emotions'] = mood_analysis['emotions']
        
        if 'title' in data:
            title = sanitize_text(data['title'])
            update_data['title'] = encrypt_data(title) if current_app.config['ENCRYPT_NOTES'] else title
        
        if 'tags' in data:
            update_data['tags'] = [sanitize_text(tag) for tag in data['tags'] if tag.strip()]
        
        # Update note
        current_app.db.notes.update_one(
            {'_id': note_object_id},
            {'$set': update_data}
        )
        
        return jsonify(create_success_response({'note_id': note_id}, "Note updated successfully")), 200
        
    except Exception as e:
        logger.error(f"Update note error: {str(e)}")
        return jsonify(create_error_response("Failed to update note", "UPDATE_NOTE_ERROR")), 500

@api_bp.route('/notes/<note_id>', methods=['DELETE'])
@jwt_required()
def delete_note(note_id):
    """Delete a specific note"""
    try:
        user_id = get_jwt_identity()
        
        # Validate note_id
        try:
            note_object_id = ObjectId(note_id)
        except:
            return jsonify(create_error_response("Invalid note ID", "INVALID_NOTE_ID")), 400
        
        # Delete note and related data
        delete_result = current_app.db.notes.delete_one({
            '_id': note_object_id,
            'user_id': user_id
        })
        
        if delete_result.deleted_count == 0:
            return jsonify(create_error_response("Note not found", "NOTE_NOT_FOUND")), 404
        
        # Delete related mood analysis
        current_app.db.mood_analyses.delete_many({'note_id': note_id})
        
        return jsonify(create_success_response({'note_id': note_id}, "Note deleted successfully")), 200
        
    except Exception as e:
        logger.error(f"Delete note error: {str(e)}")
        return jsonify(create_error_response("Failed to delete note", "DELETE_NOTE_ERROR")), 500

# Analytics endpoints
@api_bp.route('/analytics/mood-trends', methods=['GET'])
@jwt_required()
def get_mood_trends():
    """Get user's mood trends over time"""
    try:
        user_id = get_jwt_identity()
        days = min(request.args.get('days', 30, type=int), 365)  # Cap at 365 days
        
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
                    'count': {'$sum': 1},
                    'emotions': {'$push': '$emotions'}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        mood_trends = list(current_app.db.mood_analyses.aggregate(pipeline))
        
        # Process emotion aggregation
        for trend in mood_trends:
            emotion_counts = {}
            for emotions in trend['emotions']:
                if emotions:  # Check if emotions dict is not None/empty
                    for emotion, score in emotions.items():
                        if emotion not in emotion_counts:
                            emotion_counts[emotion] = []
                        emotion_counts[emotion].append(score)
            
            # Calculate average emotions
            trend['avg_emotions'] = {
                emotion: sum(scores) / len(scores)
                for emotion, scores in emotion_counts.items()
                if scores  # Only include emotions with scores
            }
            del trend['emotions']
        
        return jsonify(create_success_response({
            'mood_trends': mood_trends,
            'date_range': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat(),
                'days': days
            }
        })), 200
        
    except Exception as e:
        logger.error(f"Mood trends error: {str(e)}")
        return jsonify(create_error_response("Failed to retrieve mood trends", "MOOD_TRENDS_ERROR")), 500

@api_bp.route('/analytics/summary', methods=['GET'])
@jwt_required()
def get_analytics_summary():
    """Get analytics summary for user"""
    try:
        user_id = get_jwt_identity()
        days = request.args.get('days', 30, type=int)
        
        # Date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Aggregate data
        pipeline = [
            {
                '$match': {
                    'user_id': user_id,
                    'created_at': {'$gte': start_date, '$lte': end_date}
                }
            },
            {
                '$group': {
                    '_id': None,
                    'total_entries': {'$sum': 1},
                    'avg_mood': {'$avg': '$sentiment_score'},
                    'positive_entries': {
                        '$sum': {'$cond': [{'$gt': ['$sentiment_score', 0.2]}, 1, 0]}
                    },
                    'negative_entries': {
                        '$sum': {'$cond': [{'$lt': ['$sentiment_score', -0.2]}, 1, 0]}
                    },
                    'crisis_alerts': {
                        '$sum': {'$cond': [{'$gt': ['$crisis_score', 0.5]}, 1, 0]}
                    }
                }
            }
        ]
        
        result = list(current_app.db.mood_analyses.aggregate(pipeline))
        
        if result:
            summary = result[0]
            del summary['_id']
        else:
            summary = {
                'total_entries': 0,
                'avg_mood': 0,
                'positive_entries': 0,
                'negative_entries': 0,
                'crisis_alerts': 0
            }
        
        # Calculate streak
        recent_notes = list(current_app.db.notes.find(
            {'user_id': user_id}
        ).sort('created_at', -1).limit(30))
        
        dates = [note['created_at'].date() for note in recent_notes]
        streak = calculate_streak(dates)
        summary['streak_days'] = streak
        
        return jsonify(create_success_response(summary)), 200
        
    except Exception as e:
        logger.error(f"Analytics summary error: {str(e)}")
        return jsonify(create_error_response("Failed to retrieve analytics", "ANALYTICS_ERROR")), 500

# Chat endpoints
@api_bp.route('/chat', methods=['POST'])
@jwt_required()
def chat_with_ai():
    """Chat with AI companion"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'message' not in data or not data['message'].strip():
            return jsonify(create_error_response("Message is required", "MISSING_MESSAGE")), 400
        
        user_message = sanitize_text(data['message'])
        
        # Rate limiting check (simple implementation)
        today = datetime.utcnow().date()
        message_count = current_app.db.chat_history.count_documents({
            'user_id': user_id,
            'timestamp': {'$gte': datetime.combine(today, datetime.min.time())}
        })
        
        if message_count >= 100:  # Daily limit
            return jsonify(create_error_response("Daily message limit reached", "RATE_LIMIT")), 429
        
        # Get recent mood context
        recent_analyses = list(current_app.db.mood_analyses.find(
            {'user_id': user_id}
        ).sort('created_at', -1).limit(5))
        
        # Generate AI response
        ai_response = current_app.mood_analyzer.generate_chat_response(
            user_message, recent_analyses
        )
        
        # Save chat history
        user_chat = ChatMessage(
            user_id=user_id,
            message=user_message,
            sender='user'
        )
        
        ai_chat = ChatMessage(
            user_id=user_id,
            message=ai_response,
            sender='ai'
        )
        
        current_app.db.chat_history.insert_many([
            user_chat.to_dict(),
            ai_chat.to_dict()
        ])
        
        return jsonify(create_success_response({
            'response': ai_response,
            'timestamp': datetime.utcnow().isoformat()
        })), 200
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        return jsonify(create_error_response("Failed to generate response", "CHAT_ERROR")), 500

@api_bp.route('/chat/history', methods=['GET'])
@jwt_required()
def get_chat_history():
    """Get user's chat history"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        limit = min(request.args.get('limit', 20, type=int), 100)
        
        skip = (page - 1) * limit
        
        messages = list(current_app.db.chat_history.find(
            {'user_id': user_id}
        ).sort('timestamp', -1).skip(skip).limit(limit))
        
        # Convert ObjectId to string
        for msg in messages:
            msg['id'] = str(msg['_id'])
            del msg['_id']
        
        total_messages = current_app.db.chat_history.count_documents({'user_id': user_id})
        
        return jsonify(create_success_response({
            'messages': list(reversed(messages)),  # Reverse to show chronological order
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total_messages,
                'pages': (total_messages + limit - 1) // limit
            }
        })), 200
        
    except Exception as e:
        logger.error(f"Chat history error: {str(e)}")
        return jsonify(create_error_response("Failed to retrieve chat history", "CHAT_HISTORY_ERROR")), 500

# Recommendation endpoints
@api_bp.route('/recommendations', methods=['GET'])
@jwt_required()
def get_recommendations():
    """Get personalized recommendations for user"""
    try:
        user_id = get_jwt_identity()
        
        # Get recent mood analysis
        recent_analysis = current_app.db.mood_analyses.find_one(
            {'user_id': user_id},
            sort=[('created_at', -1)]
        )
        
        if not recent_analysis:
            # Return general recommendations if no mood data
            general_recommendations = [
                {
                    'title': 'Start Journaling',
                    'description': 'Begin tracking your thoughts and feelings daily',
                    'category': 'general',
                    'type': 'activity'
                },
                {
                    'title': 'Practice Deep Breathing',
                    'description': '5-minute breathing exercise for relaxation',
                    'category': 'wellness',
                    'type': 'exercise'
                }
            ]
            return jsonify(create_success_response(general_recommendations)), 200
        
        # Generate personalized recommendations
        recommendations = current_app.mood_analyzer.get_recommendations(recent_analysis)
        
        return jsonify(create_success_response(recommendations)), 200
        
    except Exception as e:
        logger.error(f"Recommendations error: {str(e)}")
        return jsonify(create_error_response("Failed to retrieve recommendations", "RECOMMENDATIONS_ERROR")), 500

# User profile endpoints
@api_bp.route('/user/profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    """Get user profile information"""
    try:
        user_id = get_jwt_identity()
        
        user_data = current_app.db.users.find_one({'_id': ObjectId(user_id)})
        if not user_data:
            return jsonify(create_error_response("User not found", "USER_NOT_FOUND")), 404
        
        user = User.from_dict(user_data)
        profile_data = {
            'id': str(user_data['_id']),
            'name': user.name,
            'email': user.email,
            'created_at': user.created_at.isoformat() if user.created_at else None,
            'preferences': user.preferences,
            'stats': user.stats,
            'timezone': user.timezone
        }
        
        return jsonify(create_success_response(profile_data)), 200
        
    except Exception as e:
        logger.error(f"Get profile error: {str(e)}")
        return jsonify(create_error_response("Failed to retrieve profile", "PROFILE_ERROR")), 500

@api_bp.route('/user/profile', methods=['PUT'])
@jwt_required()
def update_user_profile():
    """Update user profile information"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        update_data = {'updated_at': datetime.utcnow()}
        
        if 'name' in data:
            update_data['name'] = sanitize_text(data['name'])
        
        if 'timezone' in data:
            update_data['timezone'] = sanitize_text(data['timezone'])
        
        if 'preferences' in data:
            update_data['preferences'] = data['preferences']
        
        # Update user
        result = current_app.db.users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': update_data}
        )
        
        if result.matched_count == 0:
            return jsonify(create_error_response("User not found", "USER_NOT_FOUND")), 404
        
        return jsonify(create_success_response({'user_id': user_id}, "Profile updated successfully")), 200
        
    except Exception as e:
        logger.error(f"Update profile error: {str(e)}")
        return jsonify(create_error_response("Failed to update profile", "UPDATE_PROFILE_ERROR")), 500

# Crisis resources endpoint
@api_bp.route('/crisis-resources', methods=['GET'])
def get_crisis_resources():
    """Get crisis support resources (public endpoint)"""
    try:
        resources = current_app.mood_analyzer.get_crisis_resources()
        return jsonify(create_success_response(resources)), 200
        
    except Exception as e:
        logger.error(f"Crisis resources error: {str(e)}")
        return jsonify(create_error_response("Failed to retrieve resources", "CRISIS_RESOURCES_ERROR")), 500

# Utility function (should be in helpers but defined here for completeness)
def calculate_streak(dates: List) -> int:
    """Calculate consecutive day streak"""
    if not dates:
        return 0
    
    # Sort dates and get unique dates
    unique_dates = sorted(set(dates))
    
    if not unique_dates:
        return 0
    
    # Check if most recent date is today or yesterday
    from datetime import date
    today = date.today()
    if unique_dates[-1] not in [today, today - timedelta(days=1)]:
        return 0
    
    # Count consecutive days
    streak = 1
    current_date = unique_dates[-1]
    
    for i in range(len(unique_dates) - 2, -1, -1):
        prev_date = unique_dates[i]
        if (current_date - prev_date).days == 1:
            streak += 1
            current_date = prev_date
        else:
            break
    
    return streak