"""
AI-powered mood analysis and recommendation engine for MoodNote
"""

import re
import os
import json
import logging
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

# NLP and ML libraries
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer as VaderAnalyzer

# Transformers for advanced models
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("Transformers not available. Using basic NLP models.")

from config import Config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('corpora/wordnet')
    nltk.data.find('vader_lexicon')
except LookupError:
    logger.info("Downloading required NLTK data...")
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('vader_lexicon', quiet=True)
    nltk.download('omw-1.4', quiet=True)

class MoodAnalyzer:
    """Advanced mood analysis and recommendation system"""
    
    def __init__(self):
        """Initialize the mood analyzer with various models"""
        self.setup_nltk_tools()
        self.setup_sentiment_analyzers()
        self.setup_transformer_models()
        self.load_crisis_patterns()
        self.load_recommendation_templates()
        
    def setup_nltk_tools(self):
        """Initialize NLTK tools"""
        try:
            self.lemmatizer = WordNetLemmatizer()
            self.stop_words = set(stopwords.words('english'))
            self.nltk_sentiment = SentimentIntensityAnalyzer()
            logger.info("NLTK tools initialized successfully")
        except Exception as e:
            logger.error(f"NLTK setup error: {str(e)}")
            raise
    
    def setup_sentiment_analyzers(self):
        """Initialize sentiment analysis tools"""
        try:
            self.vader_analyzer = VaderAnalyzer()
            logger.info("Sentiment analyzers initialized")
        except Exception as e:
            logger.error(f"Sentiment analyzer setup error: {str(e)}")
            # Continue without advanced sentiment analysis
    
    def setup_transformer_models(self):
        """Initialize transformer models if available"""
        self.sentiment_pipeline = None
        self.emotion_pipeline = None
        
        if not TRANSFORMERS_AVAILABLE:
            logger.warning("Transformer models not available")
            return
        
        try:
            # Initialize sentiment analysis pipeline
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model=Config.SENTIMENT_MODEL,
                return_all_scores=True
            )
            
            # Initialize emotion detection pipeline
            self.emotion_pipeline = pipeline(
                "text-classification",
                model=Config.EMOTION_MODEL,
                return_all_scores=True
            )
            
            logger.info("Transformer models initialized successfully")
            
        except Exception as e:
            logger.warning(f"Transformer model setup failed: {str(e)}. Using basic models.")
    
    def load_crisis_patterns(self):
        """Load crisis detection patterns and keywords"""
        self.crisis_keywords = Config.CRISIS_KEYWORDS
        
        # Compile regex patterns for crisis detection
        self.crisis_patterns = [
            re.compile(r'\b(want to die|wish I was dead)\b', re.IGNORECASE),
            re.compile(r'\b(kill myself|end it all)\b', re.IGNORECASE),
            re.compile(r'\b(no point|worthless|hopeless)\b', re.IGNORECASE),
            re.compile(r'\b(hurt myself|self harm|cutting)\b', re.IGNORECASE),
            re.compile(r'\b(can\'t go on|give up|too much)\b', re.IGNORECASE)
        ]
        
        # Severity levels for crisis indicators
        self.crisis_severity = {
            'high': ['suicide', 'kill myself', 'end my life', 'want to die'],
            'medium': ['hurt myself', 'self harm', 'hopeless', 'worthless'],
            'low': ['sad', 'depressed', 'lonely', 'anxious']
        }
        
        logger.info("Crisis detection patterns loaded")
    
    def load_recommendation_templates(self):
        """Load recommendation templates"""
        self.recommendation_templates = Config.RECOMMENDATION_CATEGORIES
        
        # Mood-specific recommendations
        self.mood_recommendations = {
            'very_negative': {
                'immediate': ['breathing exercises', 'grounding techniques', 'crisis resources'],
                'short_term': ['gentle movement', 'warm bath', 'calming music'],
                'long_term': ['therapy resources', 'support groups', 'wellness apps']
            },
            'negative': {
                'immediate': ['mindfulness meditation', 'journaling prompts', 'uplifting content'],
                'short_term': ['light exercise', 'social connection', 'creative activities'],
                'long_term': ['routine building', 'goal setting', 'skill development']
            },
            'neutral': {
                'immediate': ['gratitude practice', 'reflection questions', 'learning'],
                'short_term': ['new experiences', 'social activities', 'hobbies'],
                'long_term': ['personal growth', 'relationship building', 'career development']
            },
            'positive': {
                'immediate': ['share joy', 'celebrate wins', 'help others'],
                'short_term': ['creative projects', 'adventure planning', 'skill sharing'],
                'long_term': ['goal expansion', 'mentoring', 'community building']
            },
            'very_positive': {
                'immediate': ['express gratitude', 'spread positivity', 'document moment'],
                'short_term': ['plan celebrations', 'share experiences', 'inspire others'],
                'long_term': ['leadership opportunities', 'legacy building', 'impact creation']
            }
        }
        
        logger.info("Recommendation templates loaded")
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess text for analysis"""
        if not text:
            return ""
        
        # Clean text
        text = re.sub(r'http\S+', '', text)  # Remove URLs
        text = re.sub(r'[^\w\s]', '', text)  # Remove punctuation
        text = text.lower().strip()
        
        return text
    
    def extract_keywords(self, text: str, top_k: int = 10) -> List[str]:
        """Extract key words and phrases from text"""
        try:
            # Tokenize and lemmatize
            tokens = word_tokenize(text.lower())
            lemmatized = [
                self.lemmatizer.lemmatize(word) 
                for word in tokens 
                if word.isalpha() and word not in self.stop_words and len(word) > 2
            ]
            
            # Count word frequencies
            word_freq = {}
            for word in lemmatized:
                word_freq[word] = word_freq.get(word, 0) + 1
            
            # Sort by frequency and return top keywords
            keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
            return [word for word, freq in keywords[:top_k]]
            
        except Exception as e:
            logger.error(f"Keyword extraction error: {str(e)}")
            return []
    
    def analyze_sentiment_basic(self, text: str) -> Dict[str, Any]:
        """Basic sentiment analysis using VADER and TextBlob"""
        try:
            # VADER analysis
            vader_scores = self.vader_analyzer.polarity_scores(text)
            
            # TextBlob analysis
            blob = TextBlob(text)
            textblob_polarity = blob.sentiment.polarity
            textblob_subjectivity = blob.sentiment.subjectivity
            
            # Combine scores
            compound_score = (vader_scores['compound'] + textblob_polarity) / 2
            
            # Determine sentiment label
            if compound_score >= 0.2:
                sentiment = 'positive'
            elif compound_score <= -0.2:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            return {
                'sentiment': sentiment,
                'sentiment_score': compound_score,
                'confidence': abs(compound_score),
                'details': {
                    'vader': vader_scores,
                    'textblob': {
                        'polarity': textblob_polarity,
                        'subjectivity': textblob_subjectivity
                    }
                }
            }
            
        except Exception as e:
            logger.error(f"Basic sentiment analysis error: {str(e)}")
            return {
                'sentiment': 'neutral',
                'sentiment_score': 0.0,
                'confidence': 0.0,
                'details': {}
            }
    
    def analyze_sentiment_advanced(self, text: str) -> Dict[str, Any]:
        """Advanced sentiment analysis using transformer models"""
        if not self.sentiment_pipeline:
            return self.analyze_sentiment_basic(text)
        
        try:
            # Get sentiment predictions
            results = self.sentiment_pipeline(text)
            
            # Process results
            sentiment_scores = {result['label'].lower(): result['score'] for result in results[0]}
            
            # Determine primary sentiment
            primary_sentiment = max(sentiment_scores, key=sentiment_scores.get)
            primary_score = sentiment_scores[primary_sentiment]
            
            # Convert to our scoring system (-1 to 1)
            if primary_sentiment == 'positive':
                normalized_score = primary_score
            elif primary_sentiment == 'negative':
                normalized_score = -primary_score
            else:
                normalized_score = 0.0
            
            return {
                'sentiment': primary_sentiment,
                'sentiment_score': normalized_score,
                'confidence': primary_score,
                'details': {
                    'all_scores': sentiment_scores,
                    'model': Config.SENTIMENT_MODEL
                }
            }
            
        except Exception as e:
            logger.error(f"Advanced sentiment analysis error: {str(e)}")
            return self.analyze_sentiment_basic(text)
    
    def analyze_emotions(self, text: str) -> Dict[str, float]:
        """Analyze emotions in text"""
        if not self.emotion_pipeline:
            return self._analyze_emotions_basic(text)
        
        try:
            # Get emotion predictions
            results = self.emotion_pipeline(text)
            
            # Process results
            emotions = {}
            for result in results[0]:
                emotion = result['label'].lower()
                score = result['score']
                emotions[emotion] = score
            
            return emotions
            
        except Exception as e:
            logger.error(f"Emotion analysis error: {str(e)}")
            return self._analyze_emotions_basic(text)
    
    def _analyze_emotions_basic(self, text: str) -> Dict[str, float]:
        """Basic emotion analysis using keyword matching"""
        emotion_keywords = {
            'joy': ['happy', 'excited', 'cheerful', 'delighted', 'pleased', 'glad', 'joyful'],
            'sadness': ['sad', 'depressed', 'down', 'blue', 'melancholy', 'gloomy', 'sorrowful'],
            'anger': ['angry', 'mad', 'furious', 'irritated', 'annoyed', 'frustrated', 'rage'],
            'fear': ['scared', 'afraid', 'terrified', 'anxious', 'worried', 'nervous', 'panic'],
            'surprise': ['surprised', 'shocked', 'amazed', 'astonished', 'stunned', 'bewildered'],
            'disgust': ['disgusted', 'repulsed', 'revolted', 'sickened', 'appalled', 'nauseated']
        }
        
        text_lower = text.lower()
        emotions = {}
        
        for emotion, keywords in emotion_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            # Normalize by text length and keyword count
            emotions[emotion] = min(score / max(len(keywords), 1), 1.0)
        
        return emotions
    
    def detect_crisis(self, text: str, mood_analysis: Dict = None) -> bool:
        """Detect crisis indicators in text"""
        try:
            text_lower = text.lower()
            crisis_indicators = []
            crisis_score = 0.0
            
            # Check for crisis keywords
            for keyword in self.crisis_keywords:
                if keyword in text_lower:
                    crisis_indicators.append(keyword)
                    # Weight by severity
                    if keyword in self.crisis_severity['high']:
                        crisis_score += 0.4
                    elif keyword in self.crisis_severity['medium']:
                        crisis_score += 0.2
                    else:
                        crisis_score += 0.1
            
            # Check for crisis patterns
            for pattern in self.crisis_patterns:
                if pattern.search(text):
                    crisis_indicators.append(pattern.pattern)
                    crisis_score += 0.3
            
            # Consider mood analysis if provided
            if mood_analysis:
                sentiment_score = mood_analysis.get('sentiment_score', 0)
                if sentiment_score < -0.7:
                    crisis_score += 0.2
                
                # Check emotions
                emotions = mood_analysis.get('emotions', {})
                sadness = emotions.get('sadness', 0)
                fear = emotions.get('fear', 0)
                if sadness > 0.8 or fear > 0.8:
                    crisis_score += 0.2
            
            # Crisis detected if score > 0.5 or multiple indicators
            is_crisis = crisis_score > 0.5 or len(crisis_indicators) >= 2
            
            return {
                'crisis_detected': is_crisis,
                'crisis_score': min(crisis_score, 1.0),
                'indicators': crisis_indicators,
                'severity': self._get_crisis_severity(crisis_score)
            }
            
        except Exception as e:
            logger.error(f"Crisis detection error: {str(e)}")
            return {
                'crisis_detected': False,
                'crisis_score': 0.0,
                'indicators': [],
                'severity': 'low'
            }
    
    def _get_crisis_severity(self, score: float) -> str:
        """Determine crisis severity level"""
        if score >= 0.8:
            return 'high'
        elif score >= 0.5:
            return 'medium'
        else:
            return 'low'
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """Main text analysis function"""
        try:
            if not text or len(text.strip()) < 3:
                return self._empty_analysis()
            
            start_time = datetime.now()
            
            # Preprocess text
            processed_text = self.preprocess_text(text)
            
            # Sentiment analysis
            sentiment_result = self.analyze_sentiment_advanced(text)
            
            # Emotion analysis
            emotions = self.analyze_emotions(text)
            
            # Extract keywords
            keywords = self.extract_keywords(processed_text)
            
            # Crisis detection
            crisis_result = self.detect_crisis(text, sentiment_result)
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Compile results
            analysis = {
                'sentiment': sentiment_result['sentiment'],
                'sentiment_score': sentiment_result['sentiment_score'],
                'confidence': sentiment_result['confidence'],
                'emotions': emotions,
                'keywords': keywords,
                'crisis_detected': crisis_result['crisis_detected'],
                'crisis_score': crisis_result['crisis_score'],
                'crisis_indicators': crisis_result['indicators'],
                'processing_time': processing_time,
                'text_stats': {
                    'word_count': len(text.split()),
                    'char_count': len(text),
                    'sentence_count': len(sent_tokenize(text))
                }
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Text analysis error: {str(e)}")
            return self._empty_analysis()
    
    def _empty_analysis(self) -> Dict[str, Any]:
        """Return empty analysis structure"""
        return {
            'sentiment': 'neutral',
            'sentiment_score': 0.0,
            'confidence': 0.0,
            'emotions': {},
            'keywords': [],
            'crisis_detected': False,
            'crisis_score': 0.0,
            'crisis_indicators': [],
            'processing_time': 0.0,
            'text_stats': {'word_count': 0, 'char_count': 0, 'sentence_count': 0}
        }
    
    def get_recommendations(self, mood_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate personalized recommendations based on mood analysis"""
        try:
            recommendations = []
            sentiment_score = mood_analysis.get('sentiment_score', 0)
            emotions = mood_analysis.get('emotions', {})
            crisis_detected = mood_analysis.get('crisis_detected', False)
            
            # Determine mood category
            mood_category = self._categorize_mood(sentiment_score)
            
            # Crisis recommendations take priority
            if crisis_detected:
                recommendations.extend(self._get_crisis_recommendations())
            
            # Get mood-specific recommendations
            mood_recs = self.mood_recommendations.get(mood_category, {})
            
            # Add immediate recommendations
            for activity in mood_recs.get('immediate', []):
                recommendations.append(self._create_recommendation(activity, 'immediate', mood_category))
            
            # Add emotion-specific recommendations
            dominant_emotion = max(emotions.items(), key=lambda x: x[1])[0] if emotions else None
            if dominant_emotion:
                emotion_recs = self._get_emotion_recommendations(dominant_emotion)
                recommendations.extend(emotion_recs)
            
            # Add general recommendations
            general_recs = self._get_general_recommendations(mood_category)
            recommendations.extend(general_recs)
            
            # Sort by priority and relevance
            recommendations = sorted(
                recommendations, 
                key=lambda x: (x['priority_score'], x['relevance_score']), 
                reverse=True
            )
            
            return recommendations[:10]  # Return top 10 recommendations
            
        except Exception as e:
            logger.error(f"Recommendation generation error: {str(e)}")
            return []
    
    def _categorize_mood(self, sentiment_score: float) -> str:
        """Categorize mood based on sentiment score"""
        if sentiment_score >= Config.SENTIMENT_THRESHOLDS['very_positive']:
            return 'very_positive'
        elif sentiment_score >= Config.SENTIMENT_THRESHOLDS['positive']:
            return 'positive'
        elif sentiment_score >= Config.SENTIMENT_THRESHOLDS['neutral']:
            return 'neutral'
        elif sentiment_score >= Config.SENTIMENT_THRESHOLDS['negative']:
            return 'negative'
        else:
            return 'very_negative'
    
    def _get_crisis_recommendations(self) -> List[Dict[str, Any]]:
        """Get crisis-specific recommendations"""
        return [
            {
                'title': 'Reach Out for Help',
                'description': 'Contact a crisis helpline or mental health professional immediately',
                'category': 'crisis',
                'priority_score': 100,
                'relevance_score': 100,
                'type': 'immediate_action',
                'resources': Config.CRISIS_HELPLINES
            },
            {
                'title': 'Safety Planning',
                'description': 'Create a safety plan with trusted contacts and coping strategies',
                'category': 'crisis',
                'priority_score': 95,
                'relevance_score': 95,
                'type': 'planning'
            }
        ]
    
    def _get_emotion_recommendations(self, emotion: str) -> List[Dict[str, Any]]:
        """Get emotion-specific recommendations"""
        emotion_activities = {
            'sadness': [
                {'activity': 'gentle movement', 'priority': 80},
                {'activity': 'uplifting music', 'priority': 75},
                {'activity': 'connect with friend', 'priority': 85}
            ],
            'anger': [
                {'activity': 'physical exercise', 'priority': 90},
                {'activity': 'journaling anger', 'priority': 80},
                {'activity': 'progressive muscle relaxation', 'priority': 75}
            ],
            'fear': [
                {'activity': 'breathing exercises', 'priority': 95},
                {'activity': 'grounding techniques', 'priority': 90},
                {'activity': 'calming meditation', 'priority': 85}
            ],
            'joy': [
                {'activity': 'share happiness', 'priority': 80},
                {'activity': 'creative expression', 'priority': 75},
                {'activity': 'gratitude practice', 'priority': 70}
            ]
        }
        
        activities = emotion_activities.get(emotion, [])
        return [
            self._create_recommendation(
                act['activity'], 
                'emotion_based', 
                emotion, 
                act['priority']
            ) for act in activities
        ]
    
    def _get_general_recommendations(self, mood_category: str) -> List[Dict[str, Any]]:
        """Get general recommendations for mood category"""
        category_mapping = {
            'very_negative': 'meditation',
            'negative': 'physical',
            'neutral': 'creative',
            'positive': 'social',
            'very_positive': 'learning'
        }
        
        category = category_mapping.get(mood_category, 'creative')
        template = self.recommendation_templates.get(category, {})
        activities = template.get('activities', [])
        
        return [
            self._create_recommendation(activity, 'general', mood_category, 60)
            for activity in activities[:3]
        ]
    
    def _create_recommendation(self, activity: str, rec_type: str, context: str, priority: int = 60) -> Dict[str, Any]:
        """Create a recommendation object"""
        return {
            'title': activity.title(),
            'description': f'Recommended {rec_type} activity for {context} mood',
            'category': rec_type,
            'activity': activity,
            'priority_score': priority,
            'relevance_score': priority,
            'estimated_duration': '5-15 minutes',
            'type': 'activity'
        }
    
    def get_crisis_resources(self) -> Dict[str, Any]:
        """Get crisis support resources"""
        return {
            'helplines': Config.CRISIS_HELPLINES,
            'immediate_actions': [
                'Call emergency services (911) if in immediate danger',
                'Contact a trusted friend or family member',
                'Go to the nearest emergency room',
                'Call a crisis helpline'
            ],
            'self_care': [
                'Stay with someone you trust',
                'Remove means of self-harm',
                'Practice grounding techniques',
                'Focus on breathing'
            ],
            'professional_help': [
                'Contact your therapist or doctor',
                'Visit a mental health clinic',
                'Consider inpatient treatment if needed',
                'Follow up with ongoing support'
            ]
        }
    
    def generate_chat_response(self, user_message: str, mood_context: List[Dict] = None) -> str:
        """Generate AI chatbot response"""
        try:
            # Analyze current message
            analysis = self.analyze_text(user_message)
            
            # Generate context-aware response
            if analysis['crisis_detected']:
                return self._generate_crisis_response(analysis)
            elif analysis['sentiment'] == 'negative':
                return self._generate_supportive_response(user_message, analysis)
            elif analysis['sentiment'] == 'positive':
                return self._generate_encouraging_response(user_message, analysis)
            else:
                return self._generate_neutral_response(user_message, analysis)
            
        except Exception as e:
            logger.error(f"Chat response generation error: {str(e)}")
            return "I'm here to listen and support you. How are you feeling today?"
    
    def _generate_crisis_response(self, analysis: Dict) -> str:
        """Generate crisis-appropriate response"""
        responses = [
            "I'm concerned about what you're going through. Please know that you're not alone, and help is available. Consider reaching out to a crisis helpline or trusted person immediately.",
            "It sounds like you're in a lot of pain right now. Your life has value, and there are people who want to help. Please contact a mental health professional or crisis service.",
            "Thank you for sharing something so difficult. Please prioritize your safety and reach out for professional support. You deserve care and help."
        ]
        return responses[0]  # Use first response for consistency
    
    def _generate_supportive_response(self, message: str, analysis: Dict) -> str:
        """Generate supportive response for negative emotions"""
        dominant_emotion = max(analysis['emotions'].items(), key=lambda x: x[1])[0] if analysis['emotions'] else 'sadness'
        
        emotion_responses = {
            'sadness': "I can sense that you're feeling down. It's okay to feel sad - these emotions are valid. What has been weighing on your mind?",
            'anger': "It sounds like you're feeling frustrated or angry about something. Those feelings are understandable. Would you like to talk about what's bothering you?",
            'fear': "I hear that you might be feeling anxious or worried. Fear can be overwhelming, but you're taking a positive step by expressing it. What's making you feel this way?"
        }
        
        return emotion_responses.get(dominant_emotion, "I can tell you're going through something difficult. I'm here to listen and support you. What would help you feel a bit better right now?")
    
    def _generate_encouraging_response(self, message: str, analysis: Dict) -> str:
        """Generate encouraging response for positive emotions"""
        responses = [
            "It's wonderful to hear some positivity in your words! What's been going well for you lately?",
            "I can sense some good energy in what you're sharing. It's great to see you in a positive space. What's contributing to this good feeling?",
            "That sounds really positive! It's important to acknowledge and celebrate these good moments. What else has been bringing you joy?"
        ]
        return responses[0]
    
    def _generate_neutral_response(self, message: str, analysis: Dict) -> str:
        """Generate neutral, encouraging response"""
        responses = [
            "Thank you for sharing that with me. How are you feeling overall today?",
            "I appreciate you taking the time to write. What's been on your mind lately?",
            "It's good to hear from you. What would you like to explore or talk about?"
        ]
        return responses[0]


# Utility functions for testing and validation
def test_mood_analyzer():
    """Test the mood analyzer functionality"""
    analyzer = MoodAnalyzer()
    
    test_texts = [
        "I'm feeling really happy and excited about my new job!",
        "I'm so sad and depressed. Nothing seems to matter anymore.",
        "I'm worried about the exam tomorrow but trying to stay calm.",
        "I want to end my life. I can't take this anymore.",
        "Today was okay, nothing special happened."
    ]
    
    print("Testing MoodAnalyzer...")
    for i, text in enumerate(test_texts, 1):
        print(f"\nTest {i}: {text}")
        analysis = analyzer.analyze_text(text)
        
        print(f"Sentiment: {analysis['sentiment']} ({analysis['sentiment_score']:.2f})")
        print(f"Crisis detected: {analysis['crisis_detected']}")
        if analysis['emotions']:
            top_emotion = max(analysis['emotions'].items(), key=lambda x: x[1])
            print(f"Top emotion: {top_emotion[0]} ({top_emotion[1]:.2f})")
        
        recommendations = analyzer.get_recommendations(analysis)
        if recommendations:
            print(f"Top recommendation: {recommendations[0]['title']}")


if __name__ == "__main__":
    test_mood_analyzer()