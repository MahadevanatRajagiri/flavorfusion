# FlavorFusion - AI Recipe Generator

A Django-based AI recipe generator using Google Gemini. Generate personalized recipes from ingredients you have on hand.

## Features

- **AI Recipe Generation** – Uses Google Gemini to suggest recipes
- **User Accounts** – Register, login, save recipes
- **Search History** – Re-run past searches
- **PDF Export** – Download saved recipes as PDF
- **Deployment Ready** – Docker, Gunicorn, WhiteNoise

## Quick Start

### 1. Create virtual environment

```bash
cd flavorfusion
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux/Mac
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
copy .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. Create superuser (optional)

```bash
python manage.py createsuperuser
```

### 6. Run development server

```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000

## Environment Variables

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | Google Gemini API key (required for AI) |
| `DJANGO_SECRET_KEY` | Django secret (required in production) |
| `DEBUG` | Set `False` in production |
| `ALLOWED_HOSTS` | Comma-separated hosts |
| `DB_*` or `DATABASE_URL` | Database connection |

## Deployment

### Docker

```bash
cp .env.example .env
# Edit .env with production values
docker-compose up -d
```

### Manual (e.g. Railway, Heroku, VPS)

1. Set environment variables
2. `python manage.py migrate`
3. `python manage.py collectstatic --noinput`
4. Run with Gunicorn: `gunicorn config.wsgi:application --bind 0.0.0.0:8000`

## Project Structure

```
flavorfusion/
├── config/           # Django settings
├── recipes/          # Main app (models, views, services)
├── templates/        # HTML templates
├── static/           # Static files (CSS, images)
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## License

MIT
