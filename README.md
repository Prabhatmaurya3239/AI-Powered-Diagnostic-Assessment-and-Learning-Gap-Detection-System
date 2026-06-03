# Diagnostic Learning Platform

A comprehensive Django 5 REST API for AI-Powered Diagnostic Assessment and Learning Gap Detection.

## Architecture Overview

This platform helps teachers identify why students make mistakes and automatically detect learning gaps using a skill graph. It combines:

- **Django 5 + DRF** - REST API framework
- **PostgreSQL** - Relational data (users, attempts, campaigns)
- **Neo4j** - Skill graph management (prerequisites, dependencies)
- **Celery + Redis** - Asynchronous AI processing
- **OpenAI/Gemini** - AI-powered analysis and feedback
- **Bootstrap 5** - Server-rendered templates

## Project Structure

```
diagnostic_learning_platform/
├── config/                 # Django settings & URL routing
├── apps/
│   ├── accounts/          # User authentication & roles
│   ├── skills/            # Skill management & Neo4j integration
│   ├── assessments/       # Campaign management
│   ├── diagnostic_items/  # Questions/items
│   ├── attempts/          # Student responses
│   ├── analytics/         # Dashboard & analytics (stub)
│   ├── recommendations/   # Learning paths (stub)
│   ├── ai_engine/         # AI analysis logging (stub)
│   └── reports/           # PDF/Excel reports (stub)
├── services/
│   ├── skill_graph_service.py    # Neo4j operations
│   ├── root_cause_detection.py   # Learning gap analysis
│   ├── ai_service.py             # OpenAI/Gemini abstraction
│   └── analytics_service.py      # Analytics (stub)
├── neo4j_client/
│   └── graph_manager.py    # Neo4j driver & queries
├── core/
│   ├── permissions.py      # Role-based access control
│   ├── exceptions.py       # Custom exceptions
│   ├── pagination.py       # API pagination
│   └── authentication.py   # JWT utilities
└── requirements.txt        # Dependencies
```

## Installation

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- OpenAI API key or Gemini API key (optional for mocking)

### Quick Start with Docker

```bash
# Clone repository
cd "q:/Pro2.0/New Project"

# Copy environment file
cp .env.example .env

# Edit .env and add API keys if needed
# OPENAI_API_KEY=sk-...
# GEMINI_API_KEY=...

# Start all services
docker-compose up -d

# Wait for services to initialize
sleep 10

# Create superuser
docker exec diagnostic_web python manage.py createsuperuser

# Populate sample data
docker exec diagnostic_web python manage.py load_sample_data
```

Services will be available at:
- **Django API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs/
- **Admin Panel**: http://localhost:8000/admin/
- **Postgres**: localhost:5432
- **Neo4j Browser**: http://localhost:7474
- **Redis**: localhost:6379

### Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data
python manage.py load_sample_data

# Start development server
python manage.py runserver

# Start Celery worker (in another terminal)
celery -A config worker -l info
```

## Core Modules

### 1. Authentication (Module 1)
- User registration with role selection (Admin, Teacher, Student)
- JWT-based authentication
- Role-based access control
- User profile management

**Endpoints**:
```
POST   /api/auth/register/        # Register
POST   /api/auth/login/           # Login
GET    /api/auth/users/me/        # Get profile
PUT    /api/auth/users/profile/   # Update profile
POST   /api/auth/change-password/ # Change password
```

### 2. Skill Graph Management (Module 2)
- Create and manage skills with difficulty levels
- Define prerequisite relationships
- Synced with Neo4j for graph queries
- Learning path discovery

**Endpoints**:
```
GET    /api/skills/               # List skills
POST   /api/skills/               # Create skill (Teacher)
GET    /api/skills/{id}/          # Get skill
PUT    /api/skills/{id}/          # Update skill (Teacher)
DELETE /api/skills/{id}/          # Delete skill (Teacher)

GET    /api/skills/{id}/prerequisites/  # Get prerequisites
GET    /api/skills/{id}/dependents/     # Get dependent skills
GET    /api/skills/statistics/          # Graph statistics
POST   /api/skills/path/                # Find learning path
```

### 3. Assessment Campaigns (Module 3)
- Create assessment campaigns
- Student enrollment via access code
- Campaign lifecycle management
- Participant tracking

**Endpoints**:
```
GET    /api/assessments/campaigns/           # List campaigns
POST   /api/assessments/campaigns/           # Create campaign (Teacher)
GET    /api/assessments/campaigns/{id}/      # Get campaign
PUT    /api/assessments/campaigns/{id}/      # Update campaign (Teacher)
POST   /api/assessments/campaigns/{id}/enroll/     # Enroll student
POST   /api/assessments/campaigns/join-by-code/   # Join by access code
GET    /api/assessments/campaigns/{id}/participants/  # List participants
```

### 4. Diagnostic Items (Module 4)
- MCQ, numerical, and short answer questions
- Skill tagging
- Difficulty levels and Bloom's taxonomy
- Batch question creation

**Endpoints**:
```
GET    /api/items/               # List questions
POST   /api/items/               # Create question (Teacher)
GET    /api/items/{id}/          # Get question
PUT    /api/items/{id}/          # Update question (Teacher)
DELETE /api/items/{id}/          # Delete question (Teacher)
```

### 5. Student Attempts (Module 5)
- Track student responses
- Calculate correctness
- Store time taken and confidence
- Response history

**Endpoints**:
```
GET    /api/attempts/               # List attempts
GET    /api/attempts/{id}/          # Get attempt
POST   /api/attempts/{id}/submit-response/  # Submit answer
POST   /api/attempts/{id}/submit-attempt/   # Submit entire attempt
```

### 6. Root Cause Detection (Module 6)
- Analyze student performance
- Identify weak skills (< 60% mastery)
- Detect prerequisite failures
- Class-level skill analysis

**Service Usage**:
```python
from services.root_cause_detection import RootCauseDetectionService

analysis = RootCauseDetectionService.analyze_student_performance(
    student_id=1,
    campaign_id=1
)
# Returns: {
#   'skill_mastery': {1: 85.0, 2: 40.0, 3: 30.0},
#   'weak_skills': [2, 3],
#   'root_causes': {2: {skill_id: 3, mastery: 30, reason: '...'}},
# }
```

### 7. AI Analysis Layer (Module 7)
- Auto skill tagging for questions
- Personalized feedback generation
- Teacher insights
- Provider abstraction (OpenAI/Gemini)

**Service Usage**:
```python
from services.ai_service import AIServiceFactory

ai = AIServiceFactory.get_service()

# Auto skill tagging
tags = ai.auto_skill_tagging("Calculate 3/4 × 2/5")
# Returns: {skills: ['Fractions', 'Multiplication'], difficulty: 3, bloom_level: 'apply'}

# Generate feedback
feedback = ai.generate_feedback(
    question_text="...",
    student_answer="...",
    correct_answer="...",
    skills=[...],
    mastery_data={...}
)

# Generate insights
insights = ai.generate_teacher_insights(campaign_analysis)
```

### 8-10. Additional Modules (Stubs)
The following modules are structured but need implementation:
- **Personalized Recommendations**: Learning path generation
- **Analytics Dashboard**: Class and student dashboards
- **Reporting**: PDF/Excel report generation
- **AI Engine**: Logging and management of AI calls

## Database Schema

### PostgreSQL (Relational Data)

```
accounts_user
├── User role (admin, teacher, student)
├── Personal info (email, name, phone)
└── Profile (school, grade, bio, picture)

assessments_assessmentcampaign
├── title, description
├── start_date, end_date, duration
├── status (draft, active, closed)
└── access_code

assessments_campaignparticipant
├── campaign_id, student_id
├── joined_at, completed_at
└── score

diagnostic_items_diagnosticitem
├── campaign_id
├── question_text, question_type
├── difficulty_level, bloom_level
└── correct_answer, explanation

diagnostic_items_mcqoption
├── item_id
├── option_text, is_correct
└── position

diagnostic_items_diagnosticitemskill
├── item_id, skill_id
└── proficiency_required

attempts_attempt
├── campaign_id, student_id
├── started_at, completed_at
├── status, total_score, percentage
└── ...

attempts_attemptresponse
├── attempt_id, item_id
├── response_text, response_mcq_option_id
├── is_correct, confidence_score, time_taken_seconds
├── ai_feedback, root_causes (JSON)
└── ...
```

### Neo4j (Skill Graph)

```
(:Skill {id, name, difficulty, subject})
  -[:PREREQUISITE_FOR]->(:Skill)
  -[:RELATED_TO]->(:Skill)
  -[:REINFORCES]->(:Skill)
```

**Example Query - Find Learning Path**:
```
MATCH path = shortestPath(
  (start:Skill {id: 3})-[:PREREQUISITE_FOR*]->(end:Skill {id: 5})
)
RETURN [node IN nodes(path) | node.name]
```

## API Response Examples

### Get Skill with Prerequisites

```bash
GET /api/skills/5/prerequisites/

Response:
{
  "prerequisites": [
    {
      "id": 3,
      "name": "Multiplication",
      "difficulty_level": 2,
      "subject": "mathematics"
    },
    {
      "id": 1,
      "name": "Tables",
      "difficulty_level": 1,
      "subject": "mathematics"
    }
  ]
}
```

### Analyze Student Performance

```python
POST /api/analytics/student/1/analysis/

Response:
{
  "skill_mastery": {
    "1": 30.0,
    "2": 40.0,
    "3": 85.0
  },
  "weak_skills": [1, 2],
  "root_causes": {
    "2": {
      "skill_id": 1,
      "mastery": 30.0,
      "reason": "Weak foundation in Tables"
    }
  },
  "recommendations": [
    {
      "skill_id": 1,
      "priority": "high",
      "path": [1, 2, 3]
    }
  ]
}
```

## Configuration

### Environment Variables

```
# Django
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/diagnostic_db

# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# Redis
REDIS_URL=redis://localhost:6379/0

# AI Services
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4
GEMINI_API_KEY=...
AI_PROVIDER=openai

# JWT
JWT_SECRET_KEY=your-jwt-key
```

## Common Workflows

### 1. Teacher Creates Campaign and Questions

```python
# Create campaign
POST /api/assessments/campaigns/
{
  "title": "Grade 7 - Fractions Assessment",
  "description": "Assess student understanding of fractions",
  "subject": "mathematics",
  "start_date": "2024-01-15T00:00:00Z",
  "end_date": "2024-01-20T23:59:59Z",
  "status": "active"
}

# Create question
POST /api/items/
{
  "campaign": 1,
  "question_text": "Simplify 3/4 × 2/5",
  "question_type": "mcq",
  "difficulty_level": 3,
  "bloom_level": "apply",
  "options_data": [
    {"option_text": "6/20", "is_correct": false},
    {"option_text": "6/9", "is_correct": false},
    {"option_text": "3/10", "is_correct": true},
  ],
  "skills_data": [
    {"skill_id": 3, "proficiency_required": 3},
    {"skill_id": 2, "proficiency_required": 3},
  ]
}
```

### 2. Student Joins and Takes Assessment

```python
# Join campaign
POST /api/assessments/campaigns/join-by-code/
{"access_code": "ABC123"}

# Submit response
POST /api/attempts/1/submit-response/
{
  "item": 5,
  "response_mcq_option": 15
}

# Complete attempt
POST /api/attempts/1/submit-attempt/
```

### 3. View Results and Analytics

```python
# Get student's weak skills
GET /api/analytics/student/1/analysis/

# View class performance
GET /api/analytics/class/1/

# Download report
GET /api/reports/student/1/campaign/1/pdf/
```

## Running Tests

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.accounts

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## Future Enhancements

1. **ML-Based Root Cause Detection** - Replace rule-based with ML models
2. **Adaptive Questioning** - Adjust difficulty based on performance
3. **Collaborative Learning** - Peer-to-peer skill sharing
4. **Mobile App** - React Native companion app
5. **Real-time Collaboration** - WebSocket support for live assessments
6. **Advanced Analytics** - Predictive student outcomes
7. **Gamification** - Badges, leaderboards, points

## Troubleshooting

### Neo4j Connection Issues
```bash
# Check if Neo4j is running
curl http://localhost:7474

# Verify credentials in .env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password
```

### Database Migration Issues
```bash
# Reset migrations (development only)
python manage.py migrate accounts zero
python manage.py migrate

# Check migration status
python manage.py showmigrations
```

### Celery Issues
```bash
# Check if Redis is running
redis-cli ping

# Restart Celery worker
celery -A config worker -l info --pool=solo
```

## Contributing

1. Create feature branch: `git checkout -b feature/xyz`
2. Make changes with tests
3. Run tests and linting
4. Submit pull request

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
- Check API documentation at `/api/docs/`
- Review code comments and docstrings
- Check example workflows above
