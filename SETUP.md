# Setup Guide - Diagnostic Learning Platform

## Quick Start (Docker - Recommended)

### Prerequisites
- Docker & Docker Compose installed
- API Keys (optional, platform works with mocks)
  - OpenAI API Key: https://platform.openai.com/api-keys
  - Google Gemini API Key: https://makersuite.google.com/app/apikey

### Step 1: Clone and Configure

```bash
cd "q:/Pro2.0/New Project"

# Copy environment template
cp .env.example .env

# Edit .env with your values (optional)
# OPENAI_API_KEY=sk-...
# GEMINI_API_KEY=...
```

### Step 2: Start Services

```bash
# Build images and start all services
docker-compose up -d

# Wait 30 seconds for services to initialize
sleep 30

# View logs
docker-compose logs -f web
```

### Step 3: Initialize Database

```bash
# Run migrations
docker exec diagnostic_web python manage.py migrate

# Create superuser
docker exec diagnostic_web python manage.py createsuperuser

# Load sample data
docker exec diagnostic_web python manage.py load_sample_data
```

### Step 4: Verify Setup

```bash
# Check all services are running
docker-compose ps

# Should see: web, db, redis, neo4j, celery_worker all "Up"
```

### Access Points

```
Web App:           http://localhost:8000
Admin Panel:       http://localhost:8000/admin
API Docs:          http://localhost:8000/api/docs
Redoc:             http://localhost:8000/api/redoc
Neo4j Browser:     http://localhost:7474
  - Username: neo4j
  - Password: neo4j_password
```

### Test Credentials

After running `load_sample_data`:

```
Admin:    admin / admin123
Teacher:  teacher1 / password123
Student:  student1 / password123

Campaign Access Code: MATH01
```

---

## Local Development Setup

### Prerequisites
- Python 3.11+
- PostgreSQL 14+
- Redis 7+
- Neo4j 5+

### Step 1: Create Virtual Environment

```bash
cd "q:/Pro2.0/New Project"

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Copy environment file
cp .env.example .env

# Edit .env with your local values
# DATABASE_URL=postgresql://user:password@localhost:5432/diagnostic_db
# NEO4J_URI=bolt://localhost:7687
# REDIS_URL=redis://localhost:6379/0
```

### Step 4: Start External Services

#### PostgreSQL
```bash
# Windows (using PostgreSQL installer)
psql -U postgres
CREATE DATABASE diagnostic_db;
CREATE USER diagnostic_user WITH PASSWORD 'diagnostic_password';
ALTER ROLE diagnostic_user SET client_encoding TO 'utf8';
GRANT ALL PRIVILEGES ON DATABASE diagnostic_db TO diagnostic_user;
```

#### Redis
```bash
# Windows (using WSL or native binary)
redis-server
```

#### Neo4j
```bash
# Download from https://neo4j.com/download
# Windows: neo4j install-service
# macOS: brew install neo4j && brew services start neo4j
# Linux: sudo systemctl start neo4j

# Access: http://localhost:7474
# Default: neo4j / neo4j
# Change password on first login
```

### Step 5: Run Migrations

```bash
python manage.py migrate
```

### Step 6: Create Superuser

```bash
python manage.py createsuperuser
```

### Step 7: Load Sample Data

```bash
python manage.py load_sample_data
```

### Step 8: Start Development Server

```bash
# Terminal 1: Django
python manage.py runserver

# Terminal 2: Celery Worker
celery -A config worker -l info --pool=solo

# Terminal 3 (Optional): Celery Flower (monitoring)
celery -A config flower
```

### Access Points

```
Web App:           http://localhost:8000
Admin Panel:       http://localhost:8000/admin
API Docs:          http://localhost:8000/api/docs
Celery Flower:     http://localhost:5555 (if running)
```

---

## First Steps After Setup

### 1. Login to Admin

1. Go to http://localhost:8000/admin
2. Use superuser credentials
3. Explore the data models

### 2. Test API

```bash
# Get API token
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "teacher1", "password": "password123"}'

# Response:
# {"access": "eyJ0eXAiOiJKV1QiLCJhbGc...", "refresh": "...", "user": {...}}

# Use token in requests
curl -X GET http://localhost:8000/api/skills/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 3. Explore Sample Data

Navigate through the API:

```bash
# List skills
GET /api/skills/

# View specific skill and prerequisites
GET /api/skills/4/  # Fractions

# List campaigns
GET /api/assessments/campaigns/

# View campaign with questions
GET /api/assessments/campaigns/1/

# Get student performance
GET /api/analytics/student/1/analysis/
```

### 4. Create Your First Campaign

```bash
# Login as teacher1

POST /api/assessments/campaigns/
{
  "title": "My Assessment",
  "description": "Testing the platform",
  "subject": "mathematics",
  "status": "active",
  "max_participants": 30
}

# Creates campaign with access code for students to join
```

---

## Troubleshooting

### Docker Issues

**"Connection refused" errors**
```bash
# Check if services are running
docker-compose ps

# View service logs
docker-compose logs <service_name>

# Restart services
docker-compose restart

# Full rebuild
docker-compose down -v
docker-compose up -d
```

**Database migration errors**
```bash
# Drop and recreate database
docker-compose exec db psql -U diagnostic_user -d diagnostic_db -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"

# Run migrations
docker-compose exec web python manage.py migrate
```

### Neo4j Connection Issues

**"Unable to connect to Neo4j" error**
```bash
# Check Neo4j is running
docker-compose logs neo4j

# Test connection
docker exec diagnostic_neo4j cypher-shell -u neo4j -p neo4j_password "MATCH (n) RETURN count(n)"

# Reset Neo4j (WARNING: deletes all skill graphs)
docker exec diagnostic_neo4j rm -rf /data/databases/graph.db
docker-compose restart neo4j
```

### Celery Issues

**Tasks not running**
```bash
# Check Celery worker
docker-compose logs celery_worker

# Check Redis
docker exec diagnostic_redis redis-cli ping

# Restart worker
docker-compose restart celery_worker
```

### Database Issues

**"Database does not exist" error**
```bash
docker-compose exec db psql -U postgres -c "CREATE DATABASE diagnostic_db;"
docker-compose exec web python manage.py migrate
```

**Migrations stuck or conflicts**
```bash
# Show migration status
python manage.py showmigrations

# Fake migration if needed
python manage.py migrate apps.accounts --fake-initial

# Reset to specific migration
python manage.py migrate apps.accounts 0001
```

---

## Common Commands

```bash
# Migrations
python manage.py makemigrations              # Create migrations
python manage.py migrate                     # Apply migrations
python manage.py showmigrations              # Show status

# Users & Data
python manage.py createsuperuser             # Create admin user
python manage.py load_sample_data            # Load test data
python manage.py shell                       # Interactive Python shell

# Development
python manage.py runserver 0.0.0.0:8000      # Run on all interfaces
python manage.py test                        # Run tests
python manage.py collectstatic                # Collect static files

# Database
python manage.py dbshell                     # Connect to database
python manage.py sqlmigrate app_name         # Preview SQL

# Celery
celery -A config worker -l info              # Start worker
celery -A config flower                      # Start monitoring
celery -A config purge                       # Clear queue
```

---

## Performance Optimization

### Cache Configuration

Edit `config/settings.py`:

```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': settings.REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

### Database Optimization

```sql
-- Add useful indexes
CREATE INDEX idx_attempt_status ON attempts_attempt(status);
CREATE INDEX idx_response_correct ON attempts_attemptresponse(is_correct);
CREATE INDEX idx_skill_difficulty ON skills_skill(difficulty_level);
```

### Enable Query Caching

```python
# In settings.py
DEBUG_TOOLBAR_CONFIG = {
    'SQL_WARNING_THRESHOLD': 500,  # 500ms
}
```

---

## Deployment Checklist

Before deploying to production:

- [ ] Set `DEBUG=False`
- [ ] Change `SECRET_KEY` to a strong value
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Set `CSRF_TRUSTED_ORIGINS`
- [ ] Use HTTPS
- [ ] Configure email backend
- [ ] Set up SSL certificates
- [ ] Configure database backups
- [ ] Set up monitoring and logging
- [ ] Configure rate limiting
- [ ] Set up CI/CD pipeline

---

## Getting Help

**Common Issues**
- Check logs: `docker-compose logs service_name`
- Read API docs: http://localhost:8000/api/docs
- Review README.md for architecture

**Development Resources**
- Django: https://docs.djangoproject.com
- DRF: https://www.django-rest-framework.org
- Neo4j: https://neo4j.com/docs
- Celery: https://docs.celeryproject.io

---

## Next Steps

1. **Customize Skills** - Add your domain-specific skills
2. **Create Assessments** - Build your first diagnostic campaign
3. **Integrate AI** - Add OpenAI/Gemini API keys
4. **Deploy** - Follow deployment checklist
5. **Monitor** - Set up logging and monitoring

Happy testing!
