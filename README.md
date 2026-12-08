# Hearth

Hearth is a membership ceramics studio. Visitors can browse the public catalogue, the gallery, and the firing schedule. Members keep draft pieces private, book their own work into an open firing, and read notices when that firing is closed or done. Stewards look after the rooms, tools, clays, glazes, and the schedule.

The live site is https://hearth-martinkolew.onrender.com. The free host sleeps after about 15 minutes without a visit. The first open shows Render's own screen for about a minute. Refresh, and Hearth loads. The instance then stays awake for about 15 minutes.

## Local setup

Python 3.12 is required. Django 6 does not run on the system Python 3.9.

Dependencies, pinned in `requirements.txt`: Django 6.1.3, Django REST framework 3.18.3, Pillow 13.0.0, psycopg 3.3.9, Gunicorn 27.0.1, and WhiteNoise 6.12.0.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ and sign in. The desk is at http://127.0.0.1:8000/admin/.

With no database variables set, the app uses SQLite at `db.sqlite3` and a local secret key. Copying `.env` is optional on your own machine. Settings read the process environment. They do not load a `.env` file by themselves.

```bash
python manage.py test
python manage.py process_jobs
```

## Groups

`migrate` creates two groups.

A new registration joins **Member**, sets the membership date to today, and logs the person in. A member can add, edit, and delete their own pieces, and can book a piece into an open firing. A new piece stays a draft. The owner and the status are set by the server, not by the form.

**Steward** keeps the catalogue and the schedule: studios, tools, clays, glazes, and firings. A steward can publish a piece and can book their own piece, and cannot add a piece. Editing and deleting a catalogue record or a firing is limited to the person who created it. A kiln needs a maximum temperature, and an open firing has to be in the future. The target temperature cannot pass the kiln.

Guests see published pieces only. A draft title on the schedule is shown as “Private piece”, except to its owner.

## Pages

| Address | Who | What |
|---|---|---|
| `/` | everyone | Home, with a count of the catalogue |
| `/about/` | everyone | About the studio |
| `/register/`, `/login/`, `/logout/` | guests, members | Join, enter, and leave. Logout is a POST |
| `/profile/`, `/profile/edit/` | signed-in | Profile. Username and membership date stay fixed |
| `/studios/`, `/clays/`, `/glazes/` | everyone | Catalogue. Stewards can create and maintain their own records |
| `/gallery/`, `/pieces/<slug>/` | everyone | Published pieces. The owner can also open a draft |
| `/pieces/mine/`, `/pieces/new/` | members | Own pieces, including drafts |
| `/firings/` | everyone | Schedule. Stewards add firings. Members book from an open firing |
| `/notices/` | signed-in | Notices for that person |
| `/page-not-found/`, `/server-error/` | everyone | Custom missing-page and server-error screens |
| `/admin/` | staff | Desk |

Lists for the gallery, schedule, studios, clays, and glazes accept a search and a sort. Temperatures use the `celsius` filter. The home page uses the `catalogue_counts` tag.

Photos are optional JPG, PNG, or WEBP files up to 2 MB.

## API

The read endpoints are public. A draft piece is absent from them. On a firing, a draft is returned as “Private piece” with no address, unless the signed-in owner is looking.

| Method | Address | Result |
|---|---|---|
| `GET` | `/api/pieces/` | Published pieces |
| `GET` | `/api/pieces/<id>/` | One published piece. A draft is 404 |
| `POST` | `/api/pieces/` | 405 |
| `GET` | `/api/firings/` | Firings and their bookings |
| `GET` | `/api/firings/<id>/` | One firing |
| `POST` | `/api/firings/<id>/bookings/` | Book your own piece. Send `{"piece": <id>}`. The firing and the member come from the server |

A guest or a user without the booking permission receives 403. Another member’s piece, a closed firing, and a second booking of the same piece are rejected. The piece stays a draft.

## Notices

Saving a firing as Closed or Done puts one `firing_notice` job on the queue. A second save does not add another waiting job. `runserver` works through the queue about every two seconds. A Gunicorn process does the same. `migrate`, tests, and `shell` do not start that loop. Run it by hand with:

```bash
python manage.py process_jobs
```

Each booked member gets one notice for that firing. The text names the kiln, the time, and the status. It does not include the piece title.

## Environment

```bash
cp .env.example .env
```

| Variable | Local default | Purpose |
|---|---|---|
| `SECRET_KEY` | a local-only key inside settings | Django secret key |
| `DEBUG` | `True` | Set `False` on the host |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated hosts allowed to serve the site |
| `CSRF_TRUSTED_ORIGINS` | empty | Full HTTPS address, for example `https://hearth.example.com` |
| `POSTGRES_DB` | empty | When set, the app uses PostgreSQL instead of SQLite |
| `POSTGRES_USER` | empty | Database user |
| `POSTGRES_PASSWORD` | empty | Database password |
| `POSTGRES_HOST` | `localhost` | Database host |
| `POSTGRES_PORT` | `5432` | Database port |
| `POSTGRES_SSLMODE` | empty | Set to `require` on a host that demands SSL |

When `DEBUG` is false, the session and CSRF cookies are sent only over HTTPS, and WhiteNoise serves the collected static files.

## Production

The host needs Python 3.12, the packages in `requirements.txt`, and a PostgreSQL database. `Procfile` starts Gunicorn and lists a release step that runs `migrate`. The free Render plan skips that release step, so the build command migrates as well.

Build command:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

Start command:

```bash
gunicorn hearth.wsgi:application --bind 0.0.0.0:$PORT
```

Set `DEBUG=False`, a long `SECRET_KEY`, `ALLOWED_HOSTS` to the host name, `CSRF_TRUSTED_ORIGINS` to the `https://` address, and the `POSTGRES_*` variables from the database. Use `POSTGRES_SSLMODE=require` when the provider asks for SSL. On this deploy the host is `hearth-martinkolew.onrender.com` and the trusted origin is `https://hearth-martinkolew.onrender.com`.

The desk account on the live site is already created. On a host with no shell, create that user from your own machine while the production `POSTGRES_*` variables are set:

```bash
python manage.py createsuperuser
```

Promote a steward from the desk by adding that user to the Steward group.

Uploaded photos are stored on the instance disk and served from `media/` while the instance is running. The free disk is cleared when the service sleeps or is deployed again, so a photo can disappear while the piece row stays.