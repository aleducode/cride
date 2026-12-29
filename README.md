# Comparte Ride

Group-bounded, invite-only carpooling API. It is also the reference project for building REST
APIs with Django: conventions and recipes are in [AGENTS.md](AGENTS.md).

## Run it

```bash
docker compose -f local.yml up --build
docker compose -f local.yml run --rm django python manage.py createsuperuser
docker compose -f local.yml run --rm django python manage.py seed_demo --password <password>
```

| What                          | Where                             |
| ----------------------------- | --------------------------------- |
| API                           | <http://localhost:8000/api/>      |
| Interactive docs (staff only) | <http://localhost:8000/api/docs/> |
| Admin                         | <http://localhost:8000/admin/>    |
| Silk profiler (staff only)    | <http://localhost:8000/silk/>     |
| Emails sent in local          | <http://localhost:8025>           |
| Celery monitor                | <http://localhost:5555>           |

## Main endpoints

| Method          | Path                                                       | What it does                                 |
| --------------- | ---------------------------------------------------------- | -------------------------------------------- |
| POST            | `/api/users/signup/`, `verify/`, `login/`                  | Create, verify and access an account         |
| GET, PUT, PATCH | `/api/users/{username}/`                                   | Own account                                  |
| GET, POST       | `/api/circles/`                                            | Discover or create circles                   |
| GET, POST       | `/api/circles/{slug}/members/`                             | List members or join with an invitation code |
| GET             | `/api/circles/{slug}/members/{username}/invitations/`      | Own invitation codes                         |
| GET, POST       | `/api/circles/{slug}/rides/`                               | List or offer rides                          |
| POST            | `/api/circles/{slug}/rides/{id}/join/`, `finish/`, `rate/` | Ride lifecycle                               |

Send the token as `Authorization: Token <access_token>`.

## Production

`production.yml` reads `.envs/.production/.django`, `.postgres` and `.caddy`, which are never
committed. They need:

- `.django`: `DJANGO_SETTINGS_MODULE=config.settings.production`, `DJANGO_SECRET_KEY`,
  `DJANGO_ALLOWED_HOSTS`, `DJANGO_ADMIN_URL`, `DATABASE_URL`, `REDIS_URL`, `SENTRY_DSN`,
  `MAILGUN_API_KEY`, `MAILGUN_DOMAIN`, `DJANGO_AWS_STORAGE_BUCKET_NAME`, AWS credentials,
  `CELERY_FLOWER_USER` and `CELERY_FLOWER_PASSWORD`.
- `.postgres`: `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`,
  `POSTGRES_PASSWORD`.
- `.caddy`: `DOMAIN_NAME`.

Run `python manage.py migrate` as a separate release step.

Upgrading a database from the previous version (PostgreSQL 10) requires a dump and a restore,
then `python manage.py create_missing_profiles`.
