# 🔍 AI Research Assistant

An intelligent research automation platform that combines web scraping, AI analysis, and modern web interface to conduct comprehensive research on any topic.

## 🎯 Features

- **Automated Web Research**: Searches and scrapes relevant sources from the web
- **AI-Powered Analysis**: Uses Groq's Llama 3.3 70B model for content summarization and insight extraction
- **Cross-Source Insights**: Identifies patterns, contradictions, and trends across multiple sources
- **Professional Reports**: Generates comprehensive research reports with confidence scoring
- **Real-time Progress**: Live progress tracking and status updates
- **Session Management**: Save, view, and manage research sessions
- **Modern UI**: Clean Streamlit interface with intuitive navigation

## 🛠️ Technology Stack

### Backend
- **Django 4.2.7** - Web framework
- **Django REST Framework** - API development
- **SQLite** - Database
- **Groq API** - AI/LLM integration (Llama 3.3 70B)
- **BeautifulSoup4** - Web scraping
- **Requests** - HTTP client

### Frontend
- **Streamlit 1.28.1** - Web interface
- **Plotly** - Data visualization
- **Pandas** - Data processing

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Groq API key

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/ai-research-assistant.git
cd ai-research-assistant
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
Create a `.env` file in the backend directory:
```bash
cd backend
echo "GROQ_API_KEY=your_groq_api_key_here" > .env
echo "SECRET_KEY=your_django_secret_key" >> .env
```

4. **Set up the database**
```bash
python manage.py migrate
```

5. **Start the backend server**
```bash
python manage.py runserver
```

6. **Start the frontend** (in a new terminal)
```bash
cd frontend
streamlit run research_app.py
```

7. **Access the application**
Open your browser and go to `http://localhost:8501`

## 📖 Usage

1. **Start New Research**: Enter your research query and select the number of sources
2. **Monitor Progress**: Watch real-time progress as the system scrapes and analyzes sources
3. **Review Results**: Examine the generated report, sources, and insights
4. **Manage Sessions**: View and manage your research history

## 🏗️ Project Structure

```
ai_research_assistant/
├── backend/
│   ├── research/                 # Django app
│   │   ├── models.py            # Database models
│   │   ├── views.py             # API endpoints
│   │   ├── research_engine.py   # Core research logic
│   │   ├── services.py          # AI services (Groq)
│   │   ├── scraping.py          # Web scraping
│   │   └── urls.py              # URL routing
│   ├── research_backend/        # Django project settings
│   └── manage.py               # Django management
├── frontend/
│   └── research_app.py         # Streamlit application
├── requirements.txt            # Python dependencies
└── README.md                  # This file
```

## 🔧 API Endpoints

- `POST /api/research/start/` - Start new research
- `GET /api/research/status/{session_id}/` - Get research status
- `GET /api/research/results/{session_id}/` - Get research results
- `GET /api/research/sessions/` - List all sessions
- `DELETE /api/research/sessions/{session_id}/` - Delete session
- `GET /api/research/health/` - Health check

## 🤖 AI Features

- **Content Summarization**: AI-powered summarization of web content
- **Insight Extraction**: Cross-source pattern recognition and analysis
- **Report Generation**: Professional research report synthesis
- **Confidence Scoring**: Automated confidence assessment for insights
- **Insight Classification**: Categorization of findings (key findings, patterns, trends, etc.)

## 📊 Research Pipeline

1. **Query Processing**: Parse and validate research query
2. **Web Search**: Search for relevant sources using Google
3. **Content Scraping**: Extract and clean content from sources
4. **AI Summarization**: Generate summaries using Groq LLM
5. **Insight Extraction**: Identify patterns and insights across sources
6. **Report Synthesis**: Create comprehensive research report
7. **Results Storage**: Save all data to database

## 🔒 Security

- Environment variable configuration for API keys
- CORS configuration for frontend-backend communication
- Input validation and sanitization
- Rate limiting for web scraping

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Groq for providing the AI/LLM API
- Django and Streamlit communities
- BeautifulSoup for web scraping capabilities

---

**Built with ❤️ for researchers, students, and analysts**
