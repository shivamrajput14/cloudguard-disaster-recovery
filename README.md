# CloudGuard

Unified Multi-Application Backup, Monitoring and Disaster Recovery Platform.

## Technology Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Alembic
- Pytest
- React and TypeScript (planned)
- AWS integration (planned)

## Implemented Features

- Health, liveness and readiness APIs
- Workspace management foundation
- Multi-application registration
- Application listing and configuration updates
- Independent backup and monitoring policies
- Secure application path validation
- Duplicate application prevention
- Soft deletion
- Database schema migrations
- Automated API and security tests

## Local Development

Create and activate a Python virtual environment.

Install dependencies:

    python -m pip install -r backend/requirements.lock.txt

Copy .env.example to .env.

Create sample application log files if required.

Initialize the database:

    python -m alembic upgrade head
    python -m scripts.init_database

Start the backend:

    python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

API documentation:

    http://127.0.0.1:8000/docs

Run automated tests:

    python -m pytest tests/ -v

## Development Roadmap

- React application management dashboard
- Persistent backup job queue
- Local backup and verification engine
- Automated backup scheduling
- Application monitoring and anomaly detection
- Emergency backups
- Disaster recovery and restore verification
- AWS integration
- Authentication and tenant authorization
- Production deployment

## Security Notice

CloudGuard is currently under development.
The API is intended for localhost use only.
Authentication and production security hardening are pending.
