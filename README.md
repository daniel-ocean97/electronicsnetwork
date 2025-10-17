# Electronics Network

Django REST API project for electronics network management.

## Setup

### Prerequisites

- Python 3.13.5+
- PostgreSQL 12+
- uv (recommended) or pip

### Installation

1. Clone the repository and navigate to the project directory
2. Install dependencies:
   ```bash
   uv sync
   ```
   or
   ```bash
   pip install -e .
   ```

3. Set up PostgreSQL database:
   ```sql
   CREATE DATABASE electronicsnetwork;
   CREATE USER postgres WITH PASSWORD 'your-password';
   GRANT ALL PRIVILEGES ON DATABASE electronicsnetwork TO postgres;
   ```

4. Copy environment variables template:
   ```bash
   cp env.example .env
   ```

5. Edit `.env` file with your database credentials:
   ```
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   DB_NAME=electronicsnetwork
   DB_USER=postgres
   DB_PASSWORD=your-password-here
   DB_HOST=localhost
   DB_PORT=5432
   ```

6. Run migrations:
   ```bash
   python manage.py migrate
   ```

7. Create superuser (optional):
   ```bash
   python manage.py createsuperuser
   ```

8. Run development server:
   ```bash
   python manage.py runserver
   ```

## API Documentation

API documentation is available at `/api/schema/swagger-ui/` when running the development server.

## Database

This project uses PostgreSQL as the database backend. Make sure PostgreSQL is installed and running before starting the application.

### Database Configuration

Database settings are configured via environment variables in the `.env` file:
- `DB_NAME`: Database name (default: electronicsnetwork)
- `DB_USER`: Database user (default: postgres)
- `DB_PASSWORD`: Database password
- `DB_HOST`: Database host (default: localhost)
- `DB_PORT`: Database port (default: 5432)

## Test data

Populate the database with demo data using the management command:

```bash
uv run python manage.py seed_data --contacts 20 --products 30 --nodes 40 --seed 42
```

All arguments are optional; defaults are shown above.
