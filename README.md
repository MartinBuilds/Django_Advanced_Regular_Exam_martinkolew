# Hearth

Membership studio for ceramic pieces, kilns, and firings.

## Local setup

Python 3.12 is required. Django 6 does not run on the system Python 3.9.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/admin/ and sign in with the superuser you just created.

The app starts with SQLite and a local secret key, so copying `.env` is optional on your own machine.

## Environment

```bash
cp .env.example .env
```

| Variable | Local default | Purpose |
|---|---|---|
| `SECRET_KEY` | a local-only key inside settings | Django secret key |
| `DEBUG` | `True` | Turn off in production |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Hosts allowed to serve the site |
| `CSRF_TRUSTED_ORIGINS` | empty | Full site address when the host serves HTTPS, for example `https://hearth.example.com` |
| `POSTGRES_DB` | empty | When set, the app uses PostgreSQL instead of SQLite |
| `POSTGRES_USER` | empty | Database user |
| `POSTGRES_PASSWORD` | empty | Database password |
| `POSTGRES_HOST` | `localhost` | Database host |
| `POSTGRES_PORT` | `5432` | Database port |
| `POSTGRES_SSLMODE` | empty | Set to `require` on a host that demands SSL |