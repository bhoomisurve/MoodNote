# 🧠 MoodNote - AI Mental Health Companion

**Author**: Bhoomika Surve

MoodNote is a comprehensive AI-powered mental health companion that helps users track their emotional wellbeing, provides intelligent mood analysis, and offers personalized recommendations for mental health improvement.

## ✨ Features

### 🔍 AI-Powered Analysis
- **Sentiment Analysis**: Uses advanced NLP models (Roberta-base-sentiment) to analyze journal entries
- **Emotion Detection**: Identifies specific emotions (joy, sadness, anger, fear, etc.) using DistilRoberta model
- **Crisis Detection**: Automatically detects concerning language patterns with configurable thresholds
- **Trend Analysis**: Tracks mood patterns over time with visual analytics

### 📝 Smart Journaling
- **Secure Storage**: MongoDB database with optional encryption for sensitive data
- **Real-time Analysis**: Instant mood feedback as you write
- **Tag System**: Organize entries with custom tags
- **Search & Filter**: Find entries by content, mood, or date

### 💬 AI Chat Companion
- **Contextual Responses**: AI understands your recent mood history
- **24/7 Availability**: Always available for support
- **Crisis Support**: Immediate resources when needed
- **Chat History**: Persistent conversation history

### 📊 Analytics & Insights
- **Mood Trends**: Visualize emotional patterns over time with Plotly charts
- **Weekly Reports**: Summary of your mental health journey
- **Streak Tracking**: Encourage consistent journaling habits
- **Emotion Breakdown**: Detailed emotion distribution analysis

### 🎯 Personalized Recommendations
- **Activity Suggestions**: Mood-based activity recommendations
- **Coping Strategies**: Personalized mental health techniques
- **Priority Scoring**: Recommendations ranked by relevance
- **Crisis Resources**: Immediate help when needed

### 🚨 Crisis Support
- **Real-time Detection**: Identifies crisis situations immediately
- **Resource Access**: Instant access to helplines and support
- **Global Coverage**: Support resources for multiple countries
- **Safety Planning**: Guided safety plan creation

## 🏗️ Architecture

### Backend (Flask API)
- **Framework**: Flask with JWT authentication
- **Database**: MongoDB with PyMongo
- **AI Models**: Hugging Face Transformers with local caching
- **Security**: bcrypt password hashing, JWT tokens
- **API Documentation**: Comprehensive endpoint documentation

### Frontend (Streamlit)
- **Framework**: Streamlit for interactive web interface
- **Visualization**: Plotly for analytics charts
- **Responsive**: Mobile-friendly design with custom CSS
- **Navigation**: Sidebar with multiple sections

### Key Components
- **MoodAnalyzer**: Advanced text analysis engine
- **User Management**: Secure authentication and profile system
- **Note System**: Journal entries with mood tracking
- **Recommendation Engine**: Personalized activity suggestions
- 📊 System Flowchart
![MoodNote Flowchart](MoodNote(flowchart).png)

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- MongoDB (local or cloud instance)
- Hugging Face API key (for model downloads)

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/moodnote.git
cd moodnote
```

### 2. Environment Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
```

### 3. Configure Environment
Edit the `.env` file with your:
- MongoDB connection string
- Hugging Face API key
- JWT secret key
- Encryption settings

### 4. Run the Application
```bash
# Start backend API (port 8000)
python app.py

# Start frontend (port 8501)
streamlit run streamlit_app.py
```

### 5. Access the Application
- **Frontend**: http://localhost:8501
- **API**: http://localhost:8000

## 📁 Project Structure

```
moodnote/
├── app.py                      # Flask application entry point
├── streamlit_app.py            # Streamlit frontend application
├── config.py                   # Configuration settings
├── models.py                   # Database models and MongoDB connection
├── mood_analyzer.py            # AI mood analysis engine
├── routes.py                   # API routes blueprint
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── README.md                   # Project documentation
```

## 🔧 Configuration

Key environment variables (see `.env.example` for complete list):

```bash
# Application
FLASK_ENV=development
SECRET_KEY=your-secret-key
DEBUG=true

# Database
MONGODB_URI=mongodb://user:pass@host:port/database

# AI/ML
HUGGINGFACE_API_KEY=your-huggingface-key
SENTIMENT_MODEL=cardiffnlp/twitter-roberta-base-sentiment-latest
EMOTION_MODEL=j-hartmann/emotion-english-distilroberta-base

# Security
JWT_SECRET=your-jwt-secret
ENCRYPT_NOTES=true
ENCRYPTION_KEY=your-32-char-encryption-key
```

## 🔒 Security & Privacy

### Data Protection
- **Password Hashing**: bcrypt for secure password storage
- **JWT Authentication**: Secure token-based authentication
- **Optional Encryption**: AES-256 encryption for sensitive note content
- **Rate Limiting**: Protection against brute force attacks

### Crisis Safety
- **Automatic Detection**: AI monitors for crisis language patterns
- **Immediate Resources**: Instant access to crisis helplines
- **Global Coverage**: Support resources for multiple countries

## 🚀 Deployment Options

### Local Development
```bash
python app.py                # Backend API
streamlit run streamlit_app.py # Frontend
```

### Production Deployment
For production, consider:
- Using Gunicorn for Flask backend
- Nginx as reverse proxy
- MongoDB Atlas for database
- Docker for containerization

## 🧪 Testing

The application includes comprehensive error handling and logging. To test:

1. Register a new user through the Streamlit interface
2. Create test journal entries
3. Check mood analysis results
4. Test crisis detection with sample texts
5. Verify recommendations are generated appropriately

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Crisis Resources

If you or someone you know is in crisis, please reach out for help immediately:

### United States
- **National Suicide Prevention Lifeline**: 988
- **Crisis Text Line**: Text HOME to 741741

### United Kingdom
- **Samaritans**: 116 123
- **SHOUT**: Text SHOUT to 85258

### International
- **Befrienders Worldwide**: https://www.befrienders.org
- **International Association for Suicide Prevention**: https://www.iasp.info/resources/Crisis_Centres/

---

**⚠️ Important Disclaimer**: MoodNote is designed to support mental health and wellbeing but is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of qualified mental health professionals with questions about your mental health condition.


**Developed by**: Bhoomika Surve
