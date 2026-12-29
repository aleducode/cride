# Comparte Ride: reference Django REST API

This repository is the example to copy when you build a REST API with Django.
Read this file first, then the module you want to imitate.

Stack: Python 3.14, Django 6.1, Django REST Framework, PostgreSQL 18, Redis, Celery,
drf-spectacular, uv, Ruff, pytest. The base is cookiecutter-django.

## Layout

```
config/            settings/{base,local,test,production}.py, api_router.py, celery_app.py
compose/           local/ and production/ images and start scripts (cookiecutter-django)
cride/
  users/ circles/ rides/     one app per domain
    models/          one file per model
    serializers/     validate input and shape output
    views/           viewsets: HTTP only
    permissions/     who can do it
    services/        writes and business rules
    selectors/       reads: filters, annotations, eager loading
    tasks.py         Celery tasks and their schedule
    admin.py
    tests/           factories.py + test_*.py
  utils/             base model, errors, pagination
```

**Each layer is a folder with one file per topic.** Never grow a single `models.py` or
`serializers.py`. The folder's `__init__.py` re-exports the public names, so callers write
`from cride.rides.models import Ride`.

Dependencies go one way: `rides -> circles -> users`. The one exception is
`users/views/users.py`, which reads the circles of the account it returns.

## Where does the code go?

| You need to                            | Put it in                           | Example                                  |
| -------------------------------------- | ----------------------------------- | ---------------------------------------- |
| Validate the shape of the input        | serializer                          | `rides/serializers/rides.py`             |
| Check who is asking                    | permission class                    | `rides/permissions/rides.py`             |
| Check a rule against the current state | service                             | `ride_join` in `rides/services/rides.py` |
| Change data                            | service                             | `circles/services/memberships.py`        |
| Read data for a list or detail         | selector                            | `rides/selectors/rides.py`               |
| Send an email or call another system   | Celery task                         | `users/tasks.py`                         |
| Run something on a schedule            | Celery task + `add_periodic_task`   | `rides/tasks.py`                         |
| Fix or load data                       | management command with `--dry-run` | `create_missing_profiles`                |

## Rules

1. **Views are thin.** Use generic mixins and override the smallest hook: `get_queryset`,
   `get_serializer_class`, `perform_create`, `perform_update`, `get_permissions`.
   Extra endpoints use `@action`, which declares its own `permission_classes`.
2. **Endpoints are closed by default.** `IsAuthenticated` is the global default. A public
   endpoint opts out explicitly and sets `throttle_scope = "auth"`.
3. **Every nested queryset is scoped by its parent.** `CircleScopedMixin` resolves the circle
   and `IsActiveCircleMember` guards it, so another circle's ride returns 404.
4. **Services take keyword-only arguments, are atomic and know nothing about HTTP.** They
   raise `ApplicationError(message, code=...)`, which becomes
   `400 {"detail": "...", "code": "ride_full"}`. Clients branch on `code`.
5. **Lock before you decide.** If a rule reads a value and then changes it, use
   `select_for_update()` first. Counters use `F()`. Uniqueness lives in a constraint.
6. **No N+1.** `select_related` and `prefetch_related` go in the selector. Every core list has
   a test that proves its query count does not grow with the rows.
7. **Tasks receive ids, are idempotent and are enqueued with `transaction.on_commit`.**
8. **Migrations only add.** Never rename or drop a column that is in production.
9. **Code is in English; what the end user reads is in Spanish**, wrapped in `gettext`.
10. **The environment holds secrets, URLs and per-deploy values.** Limits and durations are
    constants in the code.

## Add an endpoint, step by step

1. Model in `models/<topic>.py`, exported in `models/__init__.py`. Run `makemigrations`.
2. Selector for the read, with its eager loading.
3. Service for the write, with its rules and lock.
4. Serializer for input and output.
5. Permission class, if the existing ones do not cover it.
6. ViewSet in `views/<topic>.py`, registered in `config/api_router.py`.
7. Model in `admin.py`.
8. Tests: the happy path, who is refused and each broken rule.
9. Run the checks below.

## Commands

```bash
docker compose -f local.yml up                       # API, worker, beat, Postgres, Redis, Mailpit
docker compose -f local.yml run --rm django pytest
docker compose -f local.yml run --rm django python manage.py makemigrations --check
docker compose -f local.yml run --rm django python manage.py spectacular --validate --fail-on-warn --file /dev/null
docker compose -f local.yml run --rm django python manage.py seed_demo --password <password>
pre-commit install && pre-commit run --all-files
```

Change dependencies in `pyproject.toml`, run `uv lock` and rebuild the image.

## Measure with Silk

Silk is installed only in local. Open <http://localhost:8000/silk/> with a staff user, or
read it from `manage.py shell`:

```python
from silk.models import Request, SQLQuery

request = Request.objects.filter(path__contains="/rides/").latest("start_time")
print(request.num_sql_queries, request.time_taken)
for query in SQLQuery.objects.filter(request=request):
    print(query.time_taken, query.query[:120])
```

The same query repeated many times is an N+1: fix it in the selector and add a
constant-queries test like `test_ride_list_queries_are_constant`.
