# NobleSmile Backend - Django REST Framework

Portfolio-grade Django REST Framework rebuild of the original NobleSmile Spring Boot backend.

## Feature 1: Users and Authentication

Spring implementation studied:

- `auth-service` exposes CRUD endpoints at `/api/v1/users`.
- `User` stores personal/contact data, role, account flags, and timestamps.
- Email and phone are unique.
- Password is hidden from responses but stored without hashing.
- No login endpoint, JWT flow, or active Spring Security configuration exists.

Django design:

- Custom email-based `User` model.
- Passwords are hashed with Django auth.
- Simple JWT endpoints are exposed under `/api/v1/auth/`.
- User CRUD uses DRF `ModelViewSet`.
- Business logic lives in `apps.users.services.UserService`.
- Admin users can manage users.
- Non-staff users can read/update only their own account and change their password.

## Local Setup

```bash
cd noblesmile_backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Endpoints Added

- `POST /api/v1/auth/token/`
- `POST /api/v1/auth/token/refresh/`
- `POST /api/v1/auth/token/verify/`
- `GET /api/v1/users/`
- `POST /api/v1/users/`
- `GET /api/v1/users/{id}/`
- `PUT /api/v1/users/{id}/`
- `PATCH /api/v1/users/{id}/`
- `DELETE /api/v1/users/{id}/`
- `GET /api/v1/users/me/`
- `POST /api/v1/users/change-password/`

## Feature 2: Patients

Spring implementation studied:

- `patient-service` exposes CRUD endpoints at `/api/v1/patients`.
- Patient records store a raw `userId` from the auth service.
- Treatment status defaults to `ONGOING`.
- `PATCH /api/v1/patients/{id}/status?status=COMPLETED` updates status separately.
- Most updates are partial-style: only non-null request fields are applied.

Django design:

- `Patient.user` is a real one-to-one relationship to the custom user model.
- Patient profiles can only be linked to users with role `PATIENT`.
- Admin and doctor users can view/manage patient records.
- Patient users can view and update their own profile.
- Treatment status is updated through `PATCH /api/v1/patients/{id}/status/`.
- Validation covers realistic age, future last-visit dates, and insurance provider consistency.

Patient endpoints:

- `GET /api/v1/patients/`
- `POST /api/v1/patients/`
- `GET /api/v1/patients/{id}/`
- `PUT /api/v1/patients/{id}/`
- `PATCH /api/v1/patients/{id}/`
- `DELETE /api/v1/patients/{id}/`
- `PATCH /api/v1/patients/{id}/status/`
