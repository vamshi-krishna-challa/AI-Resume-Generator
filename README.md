# 🎯 Enterprise AI Resume Generator

A production-ready, multi-agent AI system that generates professional, ATS-optimized resumes using Claude AI and FastAPI.

**Status:** ✅ Ready for Production  
**License:** Enterprise  
**Built With:** FastAPI, Claude AI, Pydantic, JWT Authentication  

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [Architecture](#architecture)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Usage](#usage)
6. [API Reference](#api-reference)
7. [Deployment](#deployment)
8. [Monitoring & Logging](#monitoring--logging)
9. [Testing](#testing)
10. [Troubleshooting](#troubleshooting)

---

## ⚡ Quick Start

### 30-Second Setup

```bash
# 1. Clone/Extract project
cd enterprise-resume-generator

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set environment variables
export ANTHROPIC_API_KEY="sk-ant-..."
export SECRET_KEY="your-secret-key-here"

# 4. Run the API
python main.py

# 5. Get a token (in another terminal)
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/json" \
  -d '{"api_key": "demo-key-12345"}'

# 6. Generate a resume
curl -X POST http://localhost:8000/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d @sample_profile.json
```

**API Documentation:** Open http://localhost:8000/docs in your browser

---

## 🏗️ Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT / USER                             │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    HTTP Request (REST API)
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                     FastAPI Application (main.py)               │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  HTTP Endpoints:                                           │ │
│  │  • POST /token         - Get JWT authentication token      │ │
│  │  • POST /generate      - Generate resume (main endpoint)   │ │
│  │  • GET  /health        - Health check                      │ │
│  └────────────────────────────────────────────────────────────┘ │
└────────────────────────────┬────────────────────────────────────┘
                             │
                   CORS Middleware & Auth
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                 Authentication Layer (auth.py)                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ ✓ Validate JWT Token                                      │ │
│  │ ✓ Check API Key                                           │ │
│  │ ✓ Audit Logging                                           │ │
│  └────────────────────────────────────────────────────────────┘ │
└────────────────────────────┬────────────────────────────────────┘
                             │
                  Orchestrator coordinates
                      4 AI agents
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                    Orchestrator (orchestrator.py)               │
│                  Manages agent execution pipeline               │
│  ┌────────────┬───────────────┬──────────────┬───────────────┐  │
│  │   Agent 1  │   Agent 2     │   Agent 3    │    Agent 4    │  │
│  └────────┬───┴─────────┬─────┴────────┬─────┴────────┬──────┘  │
└───────────┼─────────────┼──────────────┼─────────────┼─────────┘
            │             │              │             │
    ┌───────▼────┐ ┌──────▼─────┐ ┌─────▼──────┐ ┌────▼───────┐
    │  Agent 1   │ │  Agent 2   │ │  Agent 3   │ │  Agent 4   │
    │  ANALYZER  │ │   ATS OPT  │ │   WRITER   │ │  REVIEWER  │
    │            │ │            │ │            │ │            │
    │ Analyzes   │ │ Optimizes  │ │ Generates  │ │ Validates  │
    │ • Career   │ │ • Keywords │ │ • Summary  │ │ • Grammar  │
    │   level    │ │ • Scoring  │ │ • Bullets  │ │ • Format   │
    │ • Domain   │ │ • Format   │ │ • Skills   │ │ • Quality  │
    │ • Skills   │ │            │ │ • Projects │ │            │
    └─────┬──────┘ └────┬───────┘ └─────┬──────┘ └────┬───────┘
          │             │              │              │
          └─────────────┴──────────────┴──────────────┘
                       │
            All agents use Claude API
                       │
          ┌────────────▼─────────────┐
          │   Claude AI (Anthropic)  │
          │                          │
          │ • LLM Processing         │
          │ • Text Analysis          │
          │ • Content Generation     │
          └────────────┬─────────────┘
                       │
           ┌───────────▼──────────────┐
           │   Structured Response    │
           │   (models.py)            │
           │                          │
           │ • Profile Analysis       │
           │ • ATS Scores             │
           │ • Resume Content         │
           │ • Quality Review         │
           │ • Overall Rating         │
           │ • Recommendations        │
           └────────────┬─────────────┘
                        │
                 Response to Client
                        │
           ┌────────────▼──────────────┐
           │   Logging & Monitoring    │
           │   • Request tracking      │
           │   • Error logging         │
           │   • Audit trail           │
           │   • Performance metrics   │
           └───────────────────────────┘
```

### Agent Communication Flow

```
USER PROFILE
    │
    ├─────────────────────────────────────────────────┐
    │                                                 │
    ▼                                                 │
┌──────────────────┐                                  │
│    AGENT 1       │                                  │
│   ANALYZER       │ Output: ProfileAnalysis          │
│                  │ • Candidate level                │
│ Analyzes:        │ • Domain                         │
│ • Experience     │ • Years of experience            │
│ • Skills         │ • Key strengths                  │
│ • Education      │ • Experience score               │
└────────┬─────────┘                                  │
         │                                            │
         ├──► INPUT TO AGENT 2 & 3                    │
         │                                            │
         ▼                                            │
    ┌─────────────────────────────┐                   │
    │      AGENT 2                │                   │
    │   ATS OPTIMIZER             │ Output:           │
    │                             │ ATSOptimization   │
    │ Analyzes:                   │ • Missing keywords│
    │ • Current keywords          │ • ATS score       │
    │ • Target role requirements  │ • Formatting tips │
    │ • Industry alignment        │ • Recommendations │
    └──────────┬──────────────────┘                   │
               │                                      │
               ├──► INPUT TO AGENT 3 & 4             │
               │                                      │
               ▼                                      │
        ┌────────────────────────┐                    │
        │     AGENT 3            │                    │
        │  RESUME WRITER         │ Output:            │
        │                        │ ResumeWriterOutput │
        │ Generates:             │ • Summary          │
        │ • Summary              │ • Experience bullets│
        │ • Experience bullets   │ • Skills section   │
        │ • Skills               │ • Projects         │
        │ • Projects             │                    │
        │ (using analysis data)  │                    │
        └────────┬───────────────┘                    │
                 │                                    │
                 ├──► INPUT TO AGENT 4               │
                 │                                    │
                 │                              ◄────┘
                 │                              │
                 ▼                              │
          ┌────────────────────────┐           │
          │     AGENT 4            │           │
          │    REVIEWER            │ Output:   │
          │                        │ ReviewerOutput
          │ Reviews:               │ • Grammar issues
          │ • Grammar/spelling     │ • Consistency check
          │ • Consistency          │ • Professionalism score
          │ • Professionalism      │ • Feedback
          │ • Structure            │ • Is ready? (yes/no)
          │ (Final quality check)  │
          └────────┬───────────────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │ Orchestrator Combines    │
        │ All 4 Agent Outputs      │
        │                          │
        │ Calculates:              │
        │ • Overall score          │
        │ • Recommendations        │
        │ • Final resume text      │
        └────────┬─────────────────┘
                 │
                 ▼
        ┌──────────────────────────┐
        │  Final Response          │
        │  ResumeGenerationResponse│
        │                          │
        │ Contains ALL:            │
        │ • Agent outputs          │
        │ • Quality scores         │
        │ • Recommendations        │
        │ • Formatted resume       │
        └──────────────────────────┘
```

---

## 📦 Installation

### Prerequisites

- Python 3.9+
- pip (Python package manager)
- Anthropic API key (get from https://console.anthropic.com)

### Step 1: Clone/Extract Project

```bash
# Navigate to project directory
cd enterprise-resume-generator
```

### Step 2: Create Virtual Environment

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Environment Variables

Create a `.env` file in the project root:

```bash
# .env file
ANTHROPIC_API_KEY="sk-ant-your-actual-key-here"
SECRET_KEY="your-super-secret-key-change-in-production"
ENVIRONMENT=development
DEBUG=true
```

Or set them in your terminal:

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export SECRET_KEY="my-secret-key"
```

### Step 5: Run the API

```bash
python main.py
```

You should see:

```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
...
Enterprise AI Resume Generator API Starting
✓ Orchestrator initialized with 4 agents
✓ Authentication system ready
✓ API endpoints available
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key | None | ✓ YES |
| `SECRET_KEY` | Secret for JWT tokens | "default-key" | ✓ YES (change!) |
| `ENVIRONMENT` | dev/staging/production | "development" | No |
| `DEBUG` | Enable debug mode | false | No |
| `LOG_LEVEL` | Logging level | INFO | No |
| `API_PORT` | Port to run on | 8000 | No |

### API Keys (Demo)

For testing, the system includes demo API keys:

```
demo-key-12345
test-key-67890
```

**⚠️ IMPORTANT:** In production, replace these with real API keys from a database!

### JWT Token Configuration

Edit in `auth.py`:

```python
TOKEN_EXPIRATION_MINUTES = 60  # Token expires in 60 minutes
```

---

## 🚀 Usage

### Workflow Overview

```
1. Get Authentication Token
   └─► POST /token
       └─► Receive JWT token

2. Prepare User Profile
   └─► Create UserProfileInput JSON

3. Generate Resume
   └─► POST /generate
       └─► Run through 4 agents
           └─► Receive ResumeGenerationResponse

4. Use Results
   └─► Display resume to user
   └─► Show quality scores
   └─► Show recommendations
```

### Step 1: Get Authentication Token

```bash
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/json" \
  -d '{
    "api_key": "demo-key-12345"
  }'
```

Response:

```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "expires_in": 3600
}
```

Save the token for the next step.

### Step 2: Prepare User Profile

Create a JSON file with user information (e.g., `profile.json`):

```json
{
  "name": "John Doe",
  "email": "john.doe@example.com",
  "phone": "555-123-4567",
  "current_role": "Senior Data Analyst",
  "target_role": "Analytics Manager",
  "target_industry": "Technology/Finance",
  "summary": "Results-driven data professional with 6+ years of experience building analytical solutions",
  
  "experiences": [
    {
      "title": "Senior Data Analyst",
      "company": "Tech Corp",
      "duration_years": 3,
      "key_achievements": [
        "Built automated reporting system reducing manual work by 40%",
        "Led data migration project saving $200K annually",
        "Mentored junior analysts on advanced SQL techniques"
      ],
      "technologies_used": ["Python", "SQL", "Tableau", "Apache Spark"]
    },
    {
      "title": "Data Analyst",
      "company": "Finance Inc",
      "duration_years": 3,
      "key_achievements": [
        "Created 50+ KPI dashboards used by C-suite",
        "Identified data quality issues improving accuracy by 15%",
        "Implemented predictive models for revenue forecasting"
      ],
      "technologies_used": ["SQL", "Excel", "Power BI", "R"]
    }
  ],
  
  "education": [
    {
      "degree": "Master's",
      "field": "Data Science",
      "institution": "State University",
      "graduation_year": 2018,
      "gpa": 3.8
    },
    {
      "degree": "Bachelor's",
      "field": "Computer Science",
      "institution": "State University",
      "graduation_year": 2016,
      "gpa": 3.7
    }
  ],
  
  "certifications": [
    {
      "name": "AWS Certified Solutions Architect",
      "issuer": "Amazon Web Services",
      "date_obtained": "2023-06-15"
    }
  ],
  
  "skills": [
    "Python", "SQL", "R", "Tableau", "Power BI", 
    "Excel", "Apache Spark", "Statistics", "Data Modeling",
    "Project Management", "Leadership", "Communication"
  ]
}
```

### Step 3: Generate Resume

```bash
curl -X POST http://localhost:8000/generate \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d @profile.json > resume_response.json
```

### Step 4: Parse Response

The response contains:

```json
{
  "request_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "timestamp": "2024-01-15T10:30:45.123456",
  "status": "success",
  "user_name": "John Doe",
  "target_role": "Analytics Manager",
  
  "profile_analysis": {
    "candidate_level": "Senior",
    "primary_domain": "Data Analytics & Business Intelligence",
    "years_experience": 6.0,
    "key_strengths": ["SQL Expertise", "Leadership Skills", "Business Acumen"],
    "experience_score": 85
  },
  
  "ats_optimization": {
    "missing_keywords": ["Management", "Agile", "Strategic Planning"],
    "ats_score": 82,
    "formatting_suggestions": ["Add metrics to achievements", "Use industry keywords"],
    "keyword_recommendations": ["Team Management", "Strategic Analytics", "Business Intelligence"],
    "industry_alignment_score": 88
  },
  
  "resume_content": {
    "professional_summary": "Results-driven Senior Data Professional...",
    "experience_bullets": {
      "Senior Data Analyst": [
        "Led cross-functional team of 8 analysts delivering 50+ KPI dashboards...",
        "Automated data pipeline reducing ETL time by 60% and saving $200K annually...",
        "Designed and implemented predictive models improving forecast accuracy to 95%..."
      ]
    },
    "skills_section": ["SQL & Database Management", "Python & R", "Tableau & Power BI"],
    "projects": [
      {
        "name": "Real-time Analytics Platform",
        "description": "Built scalable analytics infrastructure...",
        "impact": "Reduced reporting latency by 80%, improved decision-making speed"
      }
    ]
  },
  
  "review": {
    "grammar_issues": [],
    "consistency_issues": [],
    "professionalism_score": 92,
    "final_feedback": ["Strong resume", "Excellent metrics"],
    "is_ready": true
  },
  
  "overall_quality_score": 87.0,
  "recommendations_for_user": [
    "Add 'Team Management' keywords for management role targeting",
    "Consider adding more strategic accomplishments",
    "Highlight mentoring experience more prominently"
  ],
  
  "resume_text": "JOHN DOE\njohn.doe@example.com | 555-123-4567\n..."
}
```

---

## 📚 API Reference

### Endpoints Summary

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| POST | `/token` | None | Get JWT token |
| POST | `/generate` | JWT | Generate resume |
| GET | `/health` | None | Health check |
| GET | `/docs` | None | Auto-generated API docs |

### 1. GET /health

**Purpose:** Health check for monitoring

**Request:**
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:45.123456",
  "service": "Enterprise AI Resume Generator"
}
```

---

### 2. POST /token

**Purpose:** Get authentication token

**Request:**
```bash
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/json" \
  -d '{"api_key": "demo-key-12345"}'
```

**Request Body:**
```json
{
  "api_key": "demo-key-12345"
}
```

**Response (200 OK):**
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "expires_in": 3600
}
```

**Errors:**
- 401: Invalid API key

---

### 3. POST /generate

**Purpose:** Generate professional resume through 4 AI agents

**Request:**
```bash
curl -X POST http://localhost:8000/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d @profile.json
```

**Request Body:** UserProfileInput
```json
{
  "name": "string",
  "email": "user@example.com",
  "phone": "string",
  "current_role": "string",
  "target_role": "string",
  "target_industry": "string",
  "summary": "string",
  "experiences": [
    {
      "title": "string",
      "company": "string",
      "duration_years": 0.0,
      "key_achievements": ["string"],
      "technologies_used": ["string"]
    }
  ],
  "education": [
    {
      "degree": "string",
      "field": "string",
      "institution": "string",
      "graduation_year": 0,
      "gpa": 0.0
    }
  ],
  "certifications": [
    {
      "name": "string",
      "issuer": "string",
      "date_obtained": "string"
    }
  ],
  "skills": ["string"]
}
```

**Response (200 OK):** ResumeGenerationResponse
- See example in Usage section

**Errors:**
- 401: Missing/invalid token
- 422: Invalid request data
- 500: Server error

---

## 🚀 Deployment

### Development (Current Setup)

```bash
python main.py
```

### Production Deployment

#### Option 1: Using Uvicorn (Recommended)

```bash
# Install gunicorn for production WSGI server
pip install gunicorn

# Run with Gunicorn
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile - \
  --log-level info
```

#### Option 2: Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Set environment
ENV ENVIRONMENT=production
ENV DEBUG=false

# Run application
CMD ["gunicorn", "main:app", \
     "--workers", "4", \
     "--worker-class", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000"]
```

Build and run:

```bash
# Build image
docker build -t resume-generator:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -e ANTHROPIC_API_KEY="sk-ant-..." \
  -e SECRET_KEY="production-secret-key" \
  -e ENVIRONMENT=production \
  --name resume-api \
  resume-generator:latest
```

#### Option 3: Cloud Deployment

**AWS (EC2 + Application Load Balancer):**
```bash
# 1. Launch EC2 instance
# 2. Install Python, requirements
# 3. Set environment variables in `/etc/systemd/system/resume-api.service`
# 4. Start service
sudo systemctl start resume-api
sudo systemctl enable resume-api
```

**Heroku:**
```bash
# Create Procfile
web: gunicorn main:app --worker-class uvicorn.workers.UvicornWorker

# Deploy
git push heroku main
```

**AWS Lambda + API Gateway:**
- Use `mangum` wrapper
- Deploy as serverless function
- Setup API Gateway for HTTP routing

---

## 📊 Monitoring & Logging

### Logging Configuration

The application logs all activities to console and file:

```
[2024-01-15 10:30:45,123] INFO: Resume generation request from John Doe
[2024-01-15 10:30:46,456] INFO: Step 1/4: Running Profile Analyzer Agent
[2024-01-15 10:30:47,789] INFO: ✓ Profile Analysis Complete
[2024-01-15 10:30:48,012] INFO: Step 2/4: Running ATS Optimization Agent
[2024-01-15 10:30:50,345] INFO: ✓ ATS Optimization Complete - Score 82/100
[2024-01-15 10:30:51,678] INFO: Step 3/4: Running Resume Writer Agent
[2024-01-15 10:30:53,901] INFO: ✓ Resume Content Written
[2024-01-15 10:30:54,234] INFO: Step 4/4: Running Reviewer Agent
[2024-01-15 10:30:55,567] INFO: ✓ Quality Review Complete - Ready: true
[2024-01-15 10:30:55,890] INFO: ✓ Resume generation SUCCESSFUL
```

### Audit Trail

All requests are logged with timestamps, users, actions:

```
[AUDIT] User: Demo User | Action: resume_generation | Details: User: John Doe, Target: Analytics Manager | Time: 2024-01-15T10:30:45
[AUDIT] User: Demo User | Action: resume_generation_success | Details: Quality Score: 87.0 | Time: 2024-01-15T10:30:55
```

### Metrics to Monitor

In production, track these metrics:

- **Request latency:** How long each request takes
- **Success rate:** % of successful resume generations
- **Agent performance:** Time per agent
- **Error rate:** % of failed requests
- **API key usage:** Which keys generate most requests
- **Quality scores:** Average quality across resumes

---

## ✅ Testing

### Manual Testing

```bash
# 1. Check API is running
curl http://localhost:8000/health

# 2. Get token
TOKEN=$(curl -s -X POST http://localhost:8000/token \
  -H "Content-Type: application/json" \
  -d '{"api_key": "demo-key-12345"}' | grep -o '"token":"[^"]*' | cut -d'"' -f4)

echo "Token: $TOKEN"

# 3. Generate resume
curl -X POST http://localhost:8000/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d @profile.json
```

### Unit Testing (Optional)

Create `test_agents.py`:

```python
import pytest
from models import UserProfileInput
from agents import ProfileAnalyzerAgent

def test_profile_analyzer():
    # Create test profile
    profile = UserProfileInput(
        name="Test User",
        email="test@example.com",
        phone="555-1234",
        current_role="Analyst",
        target_role="Manager",
        target_industry="Tech",
        summary="Test",
        skills=["Python", "SQL"],
        experiences=[],
        education=[]
    )
    
    # Run analyzer
    result = ProfileAnalyzerAgent.analyze(profile)
    
    # Assertions
    assert result.candidate_level in ["Junior", "Mid", "Senior"]
    assert result.years_experience >= 0
    assert 0 <= result.experience_score <= 100
```

Run tests:

```bash
pytest test_agents.py -v
```

---

## 🔧 Troubleshooting

### Problem: API won't start

**Error:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```bash
pip install -r requirements.txt
```

---

### Problem: Authentication fails

**Error:**
```
"Invalid API key"
```

**Solution:**
Check that you're using one of the demo keys:
- `demo-key-12345`
- `test-key-67890`

In production, update `auth.py` with real API keys from your database.

---

### Problem: Claude API error

**Error:**
```
"Error communicating with Anthropic API"
```

**Solution:**
1. Check `ANTHROPIC_API_KEY` is set correctly
2. Verify your API key has sufficient credits
3. Check internet connection

```bash
echo $ANTHROPIC_API_KEY  # Should show your key
```

---

### Problem: Slow responses

**Cause:** Claude AI processing is network-dependent

**Solutions:**
1. This is normal - agents need time to think
2. Average response: 15-30 seconds
3. Longer profiles take longer
4. In production, consider async processing

---

### Problem: "Unauthorized" errors

**Error:**
```
401: Invalid Authorization header
```

**Solution:**
Check token format is correct:

```bash
# Correct format
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...

# Wrong formats (won't work)
Authorization: eyJ0eXAiOiJKV1QiLCJhbGc...          # Missing "Bearer"
Authorization: Bearer_eyJ0eXAiOiJKV1QiLCJhbGc...   # Wrong delimiter
```

---

## 📝 Project Files Explained

```
enterprise-resume-generator/
├── main.py                 # ← FastAPI application & HTTP endpoints
├── models.py              # ← Data structures & validation
├── agents.py              # ← 4 AI agents using Claude
├── orchestrator.py        # ← Coordinates all agents
├── auth.py               # ← Authentication & security
├── requirements.txt      # ← Python dependencies
├── README.md             # ← This file
├── Dockerfile            # ← Docker containerization
└── sample_profiles/      # ← Example user profiles for testing
    ├── data_scientist.json
    ├── software_engineer.json
    └── marketing_manager.json
```

### File Responsibilities

| File | Lines | Responsibility |
|------|-------|-----------------|
| `models.py` | ~200 | Data validation & structure |
| `auth.py` | ~150 | Security & authentication |
| `agents.py` | ~400 | 4 specialized AI agents |
| `orchestrator.py` | ~300 | Workflow coordination |
| `main.py` | ~350 | HTTP API & endpoints |

**Total:** ~1,400 lines of well-documented, production-grade code

---

## 🎓 Learning Resources

**FastAPI:**
- https://fastapi.tiangolo.com/
- Interactive API docs at `/docs`

**Pydantic:**
- https://docs.pydantic.dev/
- Data validation documentation

**Claude AI:**
- https://docs.anthropic.com/claude/reference/
- API documentation and examples

**JWT Authentication:**
- https://jwt.io/
- Token structure and security

---

## 📄 License

Enterprise License - All Rights Reserved

---

## 🤝 Support

For issues or questions:

1. Check Troubleshooting section above
2. Review logs in console output
3. Verify environment variables are set correctly
4. Check API documentation at `/docs`

---

## ✨ Key Features Recap

✅ **4 Specialized AI Agents**
- Profile Analyzer
- ATS Optimizer
- Resume Writer
- Reviewer

✅ **Enterprise Security**
- JWT authentication
- API key validation
- Audit logging
- Request tracking

✅ **Production Ready**
- Error handling
- Structured responses
- Logging & monitoring
- Docker support

✅ **Easy to Deploy**
- Single Python application
- Docker containerization
- Cloud-ready
- Scalable architecture

---

**Built with ❤️ using FastAPI + Claude AI**

*Last Updated: January 2024*
