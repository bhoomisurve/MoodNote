# 🧠 MoodNote - AI Mental Health Companion

MoodNote is a comprehensive AI-powered mental health companion that helps users track their emotional wellbeing, provides intelligent mood analysis, and offers personalized recommendations for mental health improvement.

## ✨ Features

### 🔍 AI-Powered Analysis
- **Sentiment Analysis**: Advanced NLP models analyze your journal entries
- **Emotion Detection**: Identifies specific emotions (joy, sadness, anger, fear, etc.)
- **Crisis Detection**: Automatically detects concerning language patterns
- **Trend Analysis**: Tracks mood patterns over time

### 📝 Smart Journaling
- **Encrypted Storage**: End-to-end encryption for privacy
- **Real-time Analysis**: Instant mood feedback as you write
- **Tag System**: Organize entries with custom tags
- **Search & Filter**: Find entries by content, mood, or date

### 💬 AI Chat Companion
- **Contextual Responses**: AI understands your recent mood history
- **24/7 Availability**: Always available for support
- **Therapeutic Techniques**: Incorporates CBT and mindfulness principles
- **Crisis Support**: Immediate resources when needed

### 📊 Analytics & Insights
- **Mood Trends**: Visualize emotional patterns over time
- **Weekly Reports**: Summary of your mental health journey
- **Streak Tracking**: Encourage consistent journaling habits
- **Export Data**: Download your complete history

### 🎯 Personalized Recommendations
- **Activity Suggestions**: Mood-based activity recommendations
- **Coping Strategies**: Personalized mental health techniques
- **Resource Library**: Curated mental health resources
- **Progress Tracking**: Monitor recommendation effectiveness

### 🚨 Crisis Support
- **Real-time Detection**: Identifies crisis situations immediately
- **Resource Access**: Instant access to helplines and support
- **Safety Planning**: Guided safety plan creation
- **Professional Referrals**: Connect with mental health professionals

## 🏗️ Architecture

### Backend (Flask API)
- **Framework**: Flask with JWT authentication
- **Database**: MongoDB for data storage
- **AI Models**: Hugging Face Transformers
- **Caching**: Redis for session management
- **Security**: bcrypt password hashing, AES encryption

### Frontend (Streamlit)
- **Framework**: Streamlit for interactive web interface
- **Visualization**: Plotly for analytics charts
- **Real-time**: WebSocket connection for live updates
- **Responsive**: Mobile-friendly design

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Reverse Proxy**: Nginx with SSL termination
- **Monitoring**: Prometheus & Grafana (optional)
- **Background Tasks**: Celery for async processing

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)
- MongoDB (or use Docker)
- Redis (or use Docker)

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/moodnote.git
cd moodnote
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit the environment variables
nano .env
```

### 3. Deploy with Docker
```bash
# Make deploy script executable
chmod +x scripts/deploy.sh

# Run deployment (includes monitoring stack)
./scripts/deploy.sh --monitoring
```

### 4. Access the Application
- **Frontend**: http://localhost:8501
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Monitoring**: http://localhost:3000 (Grafana)

## 🛠️ Development Setup

### Local Development
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
export FLASK_ENV=development
export MONGODB_URI=mongodb://localhost:27017/moodnote_dev

# Run Flask backend
python app.py

# In another terminal, run Streamlit frontend
streamlit run streamlit_app.py
```

### Database Setup
```bash
# Start MongoDB (if not using Docker)
mongod --dbpath ./data/db

# Initialize database
python -c "from models import init_database; init_database()"
```

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_mood_analyzer.py -v
```

## 📁 Project Structure

```
moodnote/
├── app.py                      # Flask application entry point
├── streamlit_app.py           # Streamlit frontend application
├── config.py                  # Configuration settings
├── models.py                  # Database models
├── mood_analyzer.py           # AI mood analysis engine
├── routes.py                  # API routes blueprint
├── requirements.txt           # Python dependencies
├── Dockerfile                 # Backend container configuration
├── Dockerfile.streamlit       # Frontend container configuration
├── docker-compose.yml         # Multi-service orchestration
├── .env.example              # Environment variables template
├── utils/
│   ├── helpers.py            # Utility functions
│   └── encryption.py         # Encryption utilities
├── templates/
│   ├── base.html             # Base HTML template
│   └── index.html            # Landing page template
├── static/
│   ├── css/
│   │   └── style.css         # Main stylesheet
│   └── js/
│       └── app.js            # Frontend JavaScript
├── nginx/
│   └── nginx.conf            # Reverse proxy configuration
├── scripts/
│   └── deploy.sh             # Deployment script
├── .streamlit/
│   └── config.toml           # Streamlit configuration
├── monitoring/               # Monitoring configurations
├── tests/                    # Test files
└── docs/                     # Documentation
```

## 🔧 Configuration

### Environment Variables
Key environment variables (see `.env.example` for complete list):

```bash
# Application
FLASK_ENV=production
SECRET_KEY=your-secret-key
DEBUG=false

# Database
MONGODB_URI=mongodb://user:pass@host:port/database
REDIS_URL=redis://user:pass@host:port/db

# AI/ML
HUGGINGFACE_API_KEY=your-huggingface-key
SENTIMENT_MODEL=cardiffnlp/twitter-roberta-base-sentiment-latest
EMOTION_MODEL=j-hartmann/emotion-english-distilroberta-base

# Security
ENCRYPT_NOTES=true
ENCRYPTION_KEY=your-32-char-encryption-key
JWT_SECRET=your-jwt-secret

# Features
ENABLE_CRISIS_DETECTION=true
ENABLE_CHAT=true
ENABLE_RECOMMENDATIONS=true
```

### Model Configuration
The application uses pre-trained models from Hugging Face:

- **Sentiment**: `cardiffnlp/twitter-roberta-base-sentiment-latest`
- **Emotion**: `j-hartmann/emotion-english-distilroberta-base`

Models are automatically downloaded on first use and cached locally.

## 🔒 Security & Privacy

### Data Protection
- **End-to-End Encryption**: All sensitive data encrypted with AES-256
- **Secure Authentication**: JWT tokens with bcrypt password hashing
- **Privacy by Design**: Minimal data collection, user-controlled retention
- **GDPR Compliant**: Right to access, modify, and delete personal data

### Crisis Safety
- **Automatic Detection**: AI monitors for crisis language patterns
- **Immediate Resources**: Instant access to crisis helplines
- **Professional Referrals**: Connection to mental health professionals
- **Safety Planning**: Guided creation of personal safety plans

## 📊 Monitoring & Analytics

### Health Checks
- **Application Health**: `/health` endpoint for monitoring
- **Database Health**: MongoDB connection and performance
- **AI Model Health**: Model availability and response times
- **Service Dependencies**: Redis, external APIs

### Metrics (with Prometheus)
- Request latency and throughput
- Error rates by endpoint
- User engagement metrics
- AI model performance
- Database query performance

### Logging
- Structured logging with contextual information
- Error tracking with Sentry integration
- Audit logs for sensitive operations
- Performance monitoring

## 🚀 Deployment Options

### Docker Compose (Recommended)
```bash
# Production deployment
./scripts/deploy.sh

# With monitoring
./scripts/deploy.sh --monitoring

# Skip backup
./scripts/deploy.sh --skip-backup
```

### Manual Deployment
```bash
# Backend
gunicorn --bind 0.0.0.0:8000 --workers 4 app:app

# Frontend
streamlit run streamlit_app.py --server.port 8501
```

### Cloud Deployment
The application can be deployed on various cloud platforms:

- **AWS**: ECS, EKS, or EC2 with RDS and ElastiCache
- **Google Cloud**: Cloud Run, GKE, or Compute Engine
- **Azure**: Container Instances, AKS, or App Service
- **DigitalOcean**: App Platform or Droplets

## 🧪 Testing

### Test Categories
- **Unit Tests**: Individual component testing
- **Integration Tests**: API endpoint testing
- **E2E Tests**: Complete user workflow testing
- **Performance Tests**: Load and stress testing
- **Security Tests**: Vulnerability scanning

### Running Tests
```bash
# All tests
pytest

# Specific category
pytest tests/unit/ -v
pytest tests/integration/ -v

# With coverage
pytest --cov=. --cov-report=html

# Performance tests
pytest tests/performance/ -v --benchmark-only
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Workflow
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to your branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Code Standards
- **Python**: Follow PEP 8, use Black formatter
- **JavaScript**: Use ESLint and Prettier
- **Documentation**: Update README and inline docs
- **Testing**: Maintain test coverage above 80%

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Crisis Resources

If you or someone you know is in crisis, please reach out for help immediately:

### United States
- **National Suicide Prevention Lifeline**: 988
- **Crisis Text Line**: Text HOME to 741741
- **SAMHSA National Helpline**: 1-800-662-4357

### International
- **International Association for Suicide Prevention**: https://www.iasp.info/resources/Crisis_Centres/
- **Befrienders Worldwide**: https://www.befrienders.org/

## 🙏 Acknowledgments

- **Hugging Face** for pre-trained NLP models
- **NLTK** and **VADER** for sentiment analysis tools
- **Mental Health Organizations** for guidance on crisis detection
- **Open Source Community** for various libraries and tools

## 📞 Support

- **Documentation**: [docs.moodnote.com](https://docs.moodnote.com)
- **Issues**: [GitHub Issues](https://github.com/yourusername/moodnote/issues)
- **Email**: support@moodnote.com
- **Community**: [Discord Server](https://discord.gg/moodnote)

## 🗺️ Roadmap

### Version 2.0 (Upcoming)
- [ ] Mobile application (React Native)
- [ ] Voice journaling with speech-to-text
- [ ] Group therapy support features
- [ ] Integration with wearable devices
- [ ] Advanced analytics and insights
- [ ] Multilingual support

### Version 2.1
- [ ] Therapist dashboard and tools
- [ ] Family/caregiver access features
- [ ] API for third-party integrations
- [ ] Advanced crisis intervention features
- [ ] Machine learning model improvements

---

**⚠️ Important Disclaimer**: MoodNote is designed to support mental health and wellbeing but is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of qualified mental health professionals with questions about your mental health condition.