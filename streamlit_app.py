"""
MoodNote - Streamlit Frontend Application
AI-powered mental health companion with mood tracking and analysis
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import json
from datetime import datetime, timedelta
import time
import hashlib
import hmac

# Page configuration
st.set_page_config(
    page_title="MoodNote - Mental Health Companion",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .mood-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
    
    .crisis-alert {
        background: #ffebee;
        border: 2px solid #f44336;
        padding: 1rem;
        border-radius: 8px;
        color: #c62828;
    }
    
    .recommendation-card {
        background: #e8f5e8;
        padding: 1rem;
        border-radius: 8px;
        border-left: 3px solid #4caf50;
        margin: 0.5rem 0;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    
    .sidebar-section {
        padding: 1rem 0;
        border-bottom: 1px solid #e0e0e0;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000/api"

class MoodNoteAPI:
    """API client for MoodNote backend"""
    
    def __init__(self):
        self.base_url = API_BASE_URL
        self.session = requests.Session()
        
    def set_auth_token(self, token):
        """Set authentication token"""
        self.session.headers.update({'Authorization': f'Bearer {token}'})
    
    def register(self, email, password, name):
        """Register new user"""
        data = {'email': email, 'password': password, 'name': name}
        response = self.session.post(f"{self.base_url}/auth/register", json=data)
        return response.json(), response.status_code
    
    def login(self, email, password):
        """Login user"""
        data = {'email': email, 'password': password}
        response = self.session.post(f"{self.base_url}/auth/login", json=data)
        return response.json(), response.status_code
    
    def create_note(self, content, title="", tags=None):
        """Create new note"""
        data = {'content': content, 'title': title, 'tags': tags or []}
        response = self.session.post(f"{self.base_url}/notes", json=data)
        return response.json(), response.status_code
    
    def get_notes(self, page=1, limit=10):
        """Get user notes"""
        params = {'page': page, 'limit': limit}
        response = self.session.get(f"{self.base_url}/notes", params=params)
        return response.json(), response.status_code
    
    def get_mood_trends(self, days=30):
        """Get mood trends"""
        params = {'days': days}
        response = self.session.get(f"{self.base_url}/analytics/mood-trends", params=params)
        return response.json(), response.status_code
    
    def chat_with_ai(self, message):
        """Chat with AI"""
        data = {'message': message}
        response = self.session.post(f"{self.base_url}/chat", json=data)
        return response.json(), response.status_code

# Initialize API client
api = MoodNoteAPI()

def initialize_session_state():
    """Initialize session state variables"""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user_info' not in st.session_state:
        st.session_state.user_info = {}
    if 'auth_token' not in st.session_state:
        st.session_state.auth_token = None
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'dashboard'

def show_auth_page():
    """Show authentication page"""
    st.markdown('<div class="main-header"><h1>🧠 MoodNote</h1><p>Your AI Mental Health Companion</p></div>', 
                unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.subheader("Welcome Back!")
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        
        if st.button("Login", type="primary"):
            if email and password:
                with st.spinner("Logging in..."):
                    result, status_code = api.login(email, password)
                    
                if status_code == 200:
                    st.session_state.logged_in = True
                    st.session_state.user_info = result['user']
                    st.session_state.auth_token = result['access_token']
                    api.set_auth_token(result['access_token'])
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error(result.get('error', 'Login failed'))
            else:
                st.error("Please enter both email and password")
    
    with tab2:
        st.subheader("Join MoodNote")
        name = st.text_input("Full Name", key="register_name")
        email = st.text_input("Email", key="register_email")
        password = st.text_input("Password", type="password", key="register_password")
        
        if st.button("Register", type="primary"):
            if name and email and password:
                with st.spinner("Creating account..."):
                    result, status_code = api.register(email, password, name)
                    
                if status_code == 201:
                    st.session_state.logged_in = True
                    st.session_state.user_info = result['user']
                    st.session_state.auth_token = result['access_token']
                    api.set_auth_token(result['access_token'])
                    st.success("Account created successfully!")
                    st.rerun()
                else:
                    st.error(result.get('error', 'Registration failed'))
            else:
                st.error("Please fill in all fields")

def show_sidebar():
    """Show sidebar navigation"""
    with st.sidebar:
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.write(f"Welcome, {st.session_state.user_info.get('name', 'User')}!")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Navigation
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.subheader("📱 Navigation")
        
        pages = {
            "🏠 Dashboard": "dashboard",
            "📝 New Entry": "new_entry", 
            "📊 Analytics": "analytics",
            "💬 AI Chat": "chat",
            "📚 My Notes": "notes",
            "🆘 Crisis Resources": "crisis"
        }
        
        for label, page_key in pages.items():
            if st.button(label, key=f"nav_{page_key}"):
                st.session_state.current_page = page_key
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Crisis Helpline
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.subheader("🆘 Emergency Help")
        st.error("**Crisis Helpline**\n\nUS: 988\nUK: 116 123\nText: HOME to 741741")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Logout
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.user_info = {}
            st.session_state.auth_token = None
            st.session_state.chat_history = []
            st.rerun()

def show_dashboard():
    """Show dashboard page"""
    st.markdown('<div class="main-header"><h1>🏠 Dashboard</h1></div>', unsafe_allow_html=True)
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>📝</h3>
            <h2>12</h2>
            <p>Total Notes</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>📈</h3>
            <h2>+2.1</h2>
            <p>Avg Mood</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>🔥</h3>
            <h2>7</h2>
            <p>Day Streak</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <h3>💡</h3>
            <h2>5</h2>
            <p>Recommendations</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Quick mood entry
    st.subheader("✍️ Quick Mood Entry")
    
    mood_text = st.text_area(
        "How are you feeling today?", 
        placeholder="Share your thoughts and feelings...",
        height=100
    )
    
    if st.button("Save & Analyze", type="primary"):
        if mood_text.strip():
            with st.spinner("Analyzing your mood..."):
                result, status_code = api.create_note(mood_text)
                
            if status_code == 201:
                st.success("Mood entry saved!")
                
                # Show mood analysis
                mood_analysis = result.get('mood_analysis', {})
                if mood_analysis:
                    show_mood_analysis(mood_analysis, result.get('recommendations', []))
                
                # Check for crisis alert
                if result.get('crisis_alert', {}).get('detected'):
                    show_crisis_alert(result['crisis_alert'])
            else:
                st.error("Failed to save entry")
        else:
            st.warning("Please enter some text")
    
    # Recent activity
    st.subheader("📋 Recent Activity")
    
    with st.spinner("Loading recent notes..."):
        notes_result, _ = api.get_notes(limit=5)
        
    if notes_result and 'notes' in notes_result:
        for note in notes_result['notes'][:3]:
            with st.expander(f"📝 {note.get('title') or 'Untitled'} - {note.get('created_at', '')[:10]}"):
                st.write(note.get('content', '')[:200] + "...")
                
                # Mood info
                if note.get('mood_score'):
                    sentiment = "😊 Positive" if note['mood_score'] > 0 else "😔 Negative" if note['mood_score'] < 0 else "😐 Neutral"
                    st.write(f"**Mood:** {sentiment}")

def show_new_entry():
    """Show new entry page"""
    st.markdown('<div class="main-header"><h1>📝 New Mood Entry</h1></div>', unsafe_allow_html=True)
    
    # Entry form
    title = st.text_input("Entry Title (Optional)")
    content = st.text_area(
        "How are you feeling?", 
        placeholder="Describe your current mood, thoughts, and feelings. Be as detailed as you'd like...",
        height=200
    )
    
    # Tags
    tags_input = st.text_input("Tags (comma-separated)", placeholder="anxious, work, family")
    tags = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
    
    if tags:
        st.write("**Tags:**", ', '.join([f"`{tag}`" for tag in tags]))
    
    # Submit entry
    col1, col2 = st.columns([1, 3])
    
    with col1:
        if st.button("💾 Save Entry", type="primary"):
            if content.strip():
                with st.spinner("Analyzing your mood..."):
                    result, status_code = api.create_note(content, title, tags)
                
                if status_code == 201:
                    st.success("✅ Entry saved successfully!")
                    
                    # Show detailed analysis
                    mood_analysis = result.get('mood_analysis', {})
                    recommendations = result.get('recommendations', [])
                    
                    if mood_analysis:
                        show_detailed_mood_analysis(mood_analysis, recommendations)
                    
                    # Crisis alert
                    if result.get('crisis_alert', {}).get('detected'):
                        show_crisis_alert(result['crisis_alert'])
                        
                else:
                    st.error("Failed to save entry. Please try again.")
            else:
                st.warning("Please write something about your mood")

def show_mood_analysis(analysis, recommendations):
    """Display mood analysis results"""
    st.markdown('<div class="mood-card">', unsafe_allow_html=True)
    st.subheader("🧠 Mood Analysis Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Sentiment
        sentiment = analysis.get('sentiment', 'neutral')
        score = analysis.get('sentiment_score', 0)
        
        sentiment_emoji = {
            'positive': '😊',
            'negative': '😔', 
            'neutral': '😐'
        }.get(sentiment, '😐')
        
        st.metric("Sentiment", f"{sentiment_emoji} {sentiment.title()}", f"{score:.2f}")
        
    with col2:
        # Confidence
        confidence = analysis.get('confidence', 0)
        st.metric("Confidence", f"{confidence*100:.1f}%")
    
    # Emotions
    emotions = analysis.get('emotions', {})
    if emotions:
        st.subheader("🎭 Emotions Detected")
        emotion_data = []
        for emotion, score in emotions.items():
            if score > 0.1:  # Only show significant emotions
                emotion_data.append({'Emotion': emotion.title(), 'Score': score})
        
        if emotion_data:
            df = pd.DataFrame(emotion_data)
            fig = px.bar(df, x='Emotion', y='Score', title="Emotion Analysis")
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Show recommendations
    if recommendations:
        st.subheader("💡 Personalized Recommendations")
        for rec in recommendations[:3]:
            st.markdown(f"""
            <div class="recommendation-card">
                <h4>{rec.get('title', 'Recommendation')}</h4>
                <p>{rec.get('description', '')}</p>
            </div>
            """, unsafe_allow_html=True)

def show_detailed_mood_analysis(analysis, recommendations):
    """Show detailed mood analysis"""
    st.subheader("📊 Detailed Analysis")
    
    # Create tabs for different analysis aspects
    tab1, tab2, tab3 = st.tabs(["Sentiment", "Emotions", "Recommendations"])
    
    with tab1:
        sentiment = analysis.get('sentiment', 'neutral')
        score = analysis.get('sentiment_score', 0)
        confidence = analysis.get('confidence', 0)
        
        # Gauge chart for sentiment
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = score,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Sentiment Score"},
            delta = {'reference': 0},
            gauge = {
                'axis': {'range': [None, 1]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [-1, -0.5], 'color': "lightgray"},
                    {'range': [-0.5, 0], 'color': "gray"},
                    {'range': [0, 0.5], 'color': "lightgreen"},
                    {'range': [0.5, 1], 'color': "green"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 0.9
                }
            }
        ))
        
        st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Sentiment", sentiment.title())
        with col2:
            st.metric("Confidence", f"{confidence*100:.1f}%")
    
    with tab2:
        emotions = analysis.get('emotions', {})
        if emotions:
            # Filter significant emotions
            sig_emotions = {k: v for k, v in emotions.items() if v > 0.05}
            
            if sig_emotions:
                # Radar chart for emotions
                categories = list(sig_emotions.keys())
                values = list(sig_emotions.values())
                
                fig = go.Figure()
                
                fig.add_trace(go.Scatterpolar(
                    r=values,
                    theta=categories,
                    fill='toself',
                    name='Emotions'
                ))
                
                fig.update_layout(
                    polar=dict(
                        radialaxis=dict(
                            visible=True,
                            range=[0, 1]
                        )),
                    showlegend=False,
                    title="Emotional Profile"
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Emotion breakdown
                for emotion, score in sig_emotions.items():
                    st.metric(emotion.title(), f"{score:.2f}")
        else:
            st.info("No significant emotions detected")
    
    with tab3:
        if recommendations:
            for i, rec in enumerate(recommendations[:5], 1):
                with st.expander(f"{i}. {rec.get('title', 'Recommendation')}"):
                    st.write(rec.get('description', ''))
                    
                    if rec.get('category'):
                        st.badge(rec['category'].title())
                    
                    if st.button(f"Mark as Done", key=f"rec_{i}"):
                        st.success("Great job! Recommendation completed.")
        else:
            st.info("No specific recommendations at this time.")

def show_crisis_alert(crisis_info):
    """Display crisis alert"""
    st.markdown("""
    <div class="crisis-alert">
        <h3>⚠️ Crisis Support Alert</h3>
        <p>We noticed you might be going through a difficult time. Your wellbeing matters, and help is available.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.subheader("🆘 Immediate Resources")
    
    resources = crisis_info.get('resources', {})
    helplines = resources.get('helplines', {})
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("**US Crisis Line**\n📞 988")
    
    with col2:
        st.info("**UK Samaritans**\n📞 116 123")
    
    with col3:
        st.info("**Crisis Text Line**\nText HOME to 741741")
    
    immediate_actions = resources.get('immediate_actions', [])
    if immediate_actions:
        st.subheader("🚨 Immediate Actions")
        for action in immediate_actions:
            st.write(f"• {action}")

def show_analytics():
    """Show analytics page"""
    st.markdown('<div class="main-header"><h1>📊 Mood Analytics</h1></div>', unsafe_allow_html=True)
    
    # Time period selector
    col1, col2 = st.columns([1, 3])
    
    with col1:
        days = st.selectbox("Time Period", [7, 14, 30, 90], index=2)
    
    # Get mood trends
    with st.spinner("Loading analytics..."):
        trends_result, status_code = api.get_mood_trends(days)
    
    if status_code == 200 and 'mood_trends' in trends_result:
        mood_data = trends_result['mood_trends']
        
        if mood_data:
            # Convert to DataFrame
            df = pd.DataFrame(mood_data)
            df['date'] = pd.to_datetime(df['_id'])
            
            # Mood trend line chart
            st.subheader("📈 Mood Trends Over Time")
            
            fig = px.line(
                df, 
                x='date', 
                y='avg_sentiment',
                title=f"Average Mood Score - Last {days} Days"
            )
            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Mood Score",
                yaxis_range=[-1, 1]
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Mood distribution
            st.subheader("📊 Mood Distribution")
            
            # Categorize moods
            df['mood_category'] = df['avg_sentiment'].apply(
                lambda x: 'Very Positive' if x > 0.6 
                         else 'Positive' if x > 0.2
                         else 'Neutral' if x > -0.2
                         else 'Negative' if x > -0.6
                         else 'Very Negative'
            )
            
            mood_counts = df['mood_category'].value_counts()
            
            fig = px.pie(
                values=mood_counts.values,
                names=mood_counts.index,
                title="Mood Category Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Insights
            st.subheader("🎯 Insights")
            
            avg_mood = df['avg_sentiment'].mean()
            mood_trend = "improving" if df['avg_sentiment'].iloc[-1] > df['avg_sentiment'].iloc[0] else "declining"
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Average Mood", f"{avg_mood:.2f}")
            
            with col2:
                st.metric("Trend", mood_trend.title())
            
            with col3:
                most_common_mood = mood_counts.index[0]
                st.metric("Most Common", most_common_mood)
            
            # Weekly pattern analysis
            if len(df) >= 7:
                st.subheader("📅 Weekly Patterns")
                df['weekday'] = df['date'].dt.day_name()
                weekly_mood = df.groupby('weekday')['avg_sentiment'].mean().reindex([
                    'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
                ])
                
                fig = px.bar(
                    x=weekly_mood.index,
                    y=weekly_mood.values,
                    title="Average Mood by Day of Week"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        else:
            st.info("No mood data available for the selected period. Start by creating some mood entries!")
    
    else:
        st.error("Failed to load analytics data")

def show_chat():
    """Show AI chat page"""
    st.markdown('<div class="main-header"><h1>💬 Chat with AI Companion</h1></div>', unsafe_allow_html=True)
    
    # Chat container
    chat_container = st.container()
    
    with chat_container:
        # Display chat history
        for message in st.session_state.chat_history:
            if message['sender'] == 'user':
                st.write(f"**You:** {message['text']}")
            else:
                st.write(f"**AI Companion:** {message['text']}")
            st.write("---")
    
    # Chat input
    user_message = st.text_input(
        "Message", 
        placeholder="How are you feeling? What's on your mind?",
        key="chat_input"
    )
    
    col1, col2 = st.columns([1, 5])
    
    with col1:
        send_button = st.button("Send", type="primary")
    
    if send_button and user_message:
        # Add user message to history
        st.session_state.chat_history.append({
            'sender': 'user',
            'text': user_message,
            'timestamp': datetime.now()
        })
        
        with st.spinner("AI is thinking..."):
            response, status_code = api.chat_with_ai(user_message)
        
        if status_code == 200:
            ai_response = response.get('response', 'I apologize, I could not generate a response.')
            
            # Add AI response to history
            st.session_state.chat_history.append({
                'sender': 'ai',
                'text': ai_response,
                'timestamp': datetime.now()
            })
        else:
            st.error("Failed to get AI response")
        
        # Clear input and rerun to show new messages
        st.rerun()
    
    # Quick prompts
    st.subheader("💡 Quick Prompts")
    quick_prompts = [
        "I'm feeling anxious about work",
        "I had a great day today!",
        "I'm struggling with sleep",
        "I need motivation",
        "I feel overwhelmed"
    ]
    
    cols = st.columns(len(quick_prompts))
    for i, prompt in enumerate(quick_prompts):
        with cols[i]:
            if st.button(prompt, key=f"prompt_{i}"):
                st.session_state.chat_history.append({
                    'sender': 'user',
                    'text': prompt,
                    'timestamp': datetime.now()
                })
                
                with st.spinner("AI is thinking..."):
                    response, status_code = api.chat_with_ai(prompt)
                
                if status_code == 200:
                    ai_response = response.get('response', 'I apologize, I could not generate a response.')
                    
                    st.session_state.chat_history.append({
                        'sender': 'ai', 
                        'text': ai_response,
                        'timestamp': datetime.now()
                    })
                
                st.rerun()

def show_notes():
    """Show notes page"""
    st.markdown('<div class="main-header"><h1>📚 My Mood Notes</h1></div>', unsafe_allow_html=True)
    
    # Load notes
    with st.spinner("Loading your notes..."):
        notes_result, status_code = api.get_notes(limit=20)
    
    if status_code == 200 and 'notes' in notes_result:
        notes = notes_result['notes']
        
        if notes:
            # Search and filter
            col1, col2 = st.columns([2, 1])
            
            with col1:
                search_term = st.text_input("🔍 Search notes", placeholder="Enter keywords...")
            
            with col2:
                sort_by = st.selectbox("Sort by", ["Newest First", "Oldest First", "Mood Score"])
            
            # Filter notes
            filtered_notes = notes
            if search_term:
                filtered_notes = [
                    note for note in notes 
                    if search_term.lower() in note.get('content', '').lower() 
                    or search_term.lower() in note.get('title', '').lower()
                ]
            
            # Display notes
            for note in filtered_notes:
                with st.expander(f"📝 {note.get('title') or 'Untitled'} - {note.get('created_at', '')[:10]}"):
                    st.write(note.get('content', ''))
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        mood_score = note.get('mood_score', 0)
                        sentiment = "😊 Positive" if mood_score > 0.1 else "😔 Negative" if mood_score < -0.1 else "😐 Neutral"
                        st.write(f"**Mood:** {sentiment}")
                    
                    with col2:
                        if note.get('tags'):
                            st.write(f"**Tags:** {', '.join(note['tags'])}")
                    
                    with col3:
                        st.write(f"**Words:** {note.get('word_count', 0)}")
        
        else:
            st.info("No notes found. Start by creating your first mood entry!")
    
    else:
        st.error("Failed to load notes")

def show_crisis_resources():
    """Show crisis resources page"""
    st.markdown('<div class="main-header"><h1>🆘 Crisis Resources & Support</h1></div>', unsafe_allow_html=True)
    
    st.warning("**If you are in immediate danger, please call emergency services (911) immediately.**")
    
    # Crisis hotlines
    st.subheader("📞 Crisis Hotlines")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("""
        **🇺🇸 United States**
        
        **National Suicide Prevention Lifeline**
        📞 988
        
        **Crisis Text Line**
        📱 Text HOME to 741741
        
        Available 24/7
        """)
    
    with col2:
        st.info("""
        **🇬🇧 United Kingdom**
        
        **Samaritans**
        📞 116 123
        
        **Text SHOUT**
        📱 Text SHOUT to 85258
        
        Free, confidential, 24/7
        """)
    
    with col3:
        st.info("""
        **🌍 International**
        
        **Befrienders Worldwide**
        🌐 befrienders.org
        
        **Crisis Text Line**
        Available in multiple countries
        """)
    
    # Self-care strategies
    st.subheader("🤲 Immediate Self-Care Strategies")
    
    strategies = [
        {
            "title": "🌬️ Grounding Techniques",
            "description": "5-4-3-2-1 technique: Name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste."
        },
        {
            "title": "🫁 Deep Breathing",
            "description": "Breathe in for 4 counts, hold for 4, breathe out for 6. Repeat until you feel calmer."
        },
        {
            "title": "❄️ Ice Cube Technique",
            "description": "Hold ice cubes in your hands or place them on your face to help ground yourself in the present moment."
        },
        {
            "title": "🏃 Physical Movement",
            "description": "Go for a walk, do jumping jacks, or stretch to release tension and endorphins."
        }
    ]
    
    for strategy in strategies:
        with st.expander(strategy["title"]):
            st.write(strategy["description"])
    
    # Professional help
    st.subheader("👨‍⚕️ Finding Professional Help")
    
    st.write("""
    **Types of Mental Health Professionals:**
    
    - **Psychiatrists**: Medical doctors who can prescribe medication
    - **Psychologists**: Provide therapy and psychological assessments  
    - **Licensed Therapists**: Provide counseling and therapy services
    - **Counselors**: Provide support for specific issues or life transitions
    
    **How to Find Help:**
    
    1. Contact your primary care doctor for referrals
    2. Check with your insurance provider for covered providers
    3. Use online directories like Psychology Today
    4. Contact local mental health clinics
    5. Reach out to employee assistance programs if available
    """)
    
    # Online resources
    st.subheader("💻 Online Resources")
    
    resources = [
        {
            "name": "National Alliance on Mental Illness (NAMI)",
            "url": "https://nami.org",
            "description": "Education, support groups, and advocacy"
        },
        {
            "name": "Mental Health America",
            "url": "https://mhanational.org", 
            "description": "Screening tools and educational resources"
        },
        {
            "name": "Crisis Text Line",
            "url": "https://crisistextline.org",
            "description": "Free, 24/7 crisis support via text"
        },
        {
            "name": "Mindfulness Apps",
            "url": "#",
            "description": "Headspace, Calm, Insight Timer for meditation and mindfulness"
        }
    ]
    
    for resource in resources:
        st.write(f"**{resource['name']}**")
        st.write(resource['description'])
        if resource['url'] != "#":
            st.write(f"🔗 {resource['url']}")
        st.write("---")


def main():
    """Main application function"""
    initialize_session_state()
    
    # Check authentication
    if not st.session_state.logged_in:
        show_auth_page()
        return
    
    # Set API token
    if st.session_state.auth_token:
        api.set_auth_token(st.session_state.auth_token)
    
    # Show sidebar
    show_sidebar()
    
    # Show main content based on current page
    if st.session_state.current_page == 'dashboard':
        show_dashboard()
    elif st.session_state.current_page == 'new_entry':
        show_new_entry()
    elif st.session_state.current_page == 'analytics':
        show_analytics()
    elif st.session_state.current_page == 'chat':
        show_chat()
    elif st.session_state.current_page == 'notes':
        show_notes()
    elif st.session_state.current_page == 'crisis':
        show_crisis_resources()
    else:
        show_dashboard()


if __name__ == "__main__":
    main()