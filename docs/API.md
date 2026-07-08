# API Documentation

This file will grow as backend endpoints are built.

## Authentication

### Login

| Field | Value |
| --- | --- |
| Endpoint | `/api/auth/login/` |
| Method | `POST` |
| Required role | Public |

Request:

```json
{
  "email": "admin@example.com",
  "password": "password"
}
```

Response:

```json
{
  "refresh": "jwt-refresh-token",
  "access": "jwt-access-token",
  "user": {
    "id": 1,
    "name": "Admin User",
    "email": "admin@example.com",
    "role": "admin",
    "is_active": true,
    "created_at": "2026-07-06T18:05:24.774535Z",
    "updated_at": "2026-07-06T18:05:24.921182Z"
  }
}
```

Common errors:

```json
{
  "detail": "No active account found with the given credentials"
}
```

### Current User

| Field | Value |
| --- | --- |
| Endpoint | `/api/auth/me/` |
| Method | `GET` |
| Required role | Admin or teacher |

Headers:

```text
Authorization: Bearer ACCESS_TOKEN
```

Response:

```json
{
  "id": 1,
  "name": "Admin User",
  "email": "admin@example.com",
  "role": "admin",
  "is_active": true,
  "created_at": "2026-07-06T18:05:24.774535Z",
  "updated_at": "2026-07-06T18:05:24.921182Z"
}
```

### Refresh Token

| Field | Value |
| --- | --- |
| Endpoint | `/api/auth/refresh/` |
| Method | `POST` |
| Required role | Public with valid refresh token |

Request:

```json
{
  "refresh": "jwt-refresh-token"
}
```

Response:

```json
{
  "access": "new-jwt-access-token"
}
```

### Logout

| Field | Value |
| --- | --- |
| Endpoint | `/api/auth/logout/` |
| Method | `POST` |
| Required role | Admin or teacher |

Headers:

```text
Authorization: Bearer ACCESS_TOKEN
```

Request:

```json
{
  "refresh": "jwt-refresh-token"
}
```

Response:

```text
205 Reset Content
```

## Planned Endpoints

| Endpoint | Method | Required role | Purpose |
| --- | --- | --- | --- |
| `/api/auth/login/` | `POST` | Public | Login and receive JWT tokens |
| `/api/auth/logout/` | `POST` | Admin or teacher | Logout and blacklist refresh token |
| `/api/auth/me/` | `GET` | Admin or teacher | Get current user |
| `/api/auth/refresh/` | `POST` | Public with valid refresh token | Get a new access token |
| `/api/admin/dashboard/` | `GET` | Admin | Admin dashboard summary |
| `/api/admin/teachers/` | CRUD | Admin | Manage teacher users |
| `/api/admin/students/` | CRUD | Admin | Manage students |
| `/api/admin/classes/` | CRUD | Admin | Manage school classes |
| `/api/admin/subjects/` | CRUD | Admin | Manage subjects |
| `/api/admin/teacher-assignments/` | CRUD | Admin | Assign teachers to class-subject pairs |
| `/api/admin/results/` | `GET` | Admin | View all results |
| `/api/admin/results/{id}/approve/` | `POST` | Admin | Approve a submitted result |
| `/api/teacher/dashboard/` | `GET` | Teacher | Teacher dashboard summary |
| `/api/teacher/assignments/` | `GET` | Teacher | View assigned class-subject pairs |
| `/api/teacher/assessment-setups/` | CRUD | Teacher | Manage assigned assessment setups |
| `/api/teacher/results/` | `GET`, `POST` | Teacher | View or enter assigned results |
| `/api/teacher/results/{id}/` | `PUT` | Teacher | Update assigned result |
| `/api/teacher/results/{id}/submit/` | `POST` | Teacher | Submit result for approval |
| `/api/results/{id}/pdf/` | `GET` | Admin or allowed teacher | Generate approved result PDF |
| `/api/students/{student_id}/results/pdf/` | `GET` | Internal/bot flow | Generate approved student PDF |
| `/api/bots/telegram/webhook/` | `POST` | Telegram | Telegram webhook for deployment |

## Phase 5 Implemented Endpoints

### Admin

| Endpoint | Method | Required role | Purpose |
| --- | --- | --- | --- |
| `/api/admin/dashboard/` | `GET` | Admin | Dashboard counts |
| `/api/admin/teachers/` | `GET`, `POST` | Admin | List or create teacher users |
| `/api/admin/teachers/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Admin | Manage one teacher |
| `/api/admin/classes/` | `GET`, `POST` | Admin | List or create classes |
| `/api/admin/classes/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Admin | Manage one class |
| `/api/admin/subjects/` | `GET`, `POST` | Admin | List or create subjects |
| `/api/admin/subjects/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Admin | Manage one subject |
| `/api/admin/students/` | `GET`, `POST` | Admin | List or create students |
| `/api/admin/students/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Admin | Manage one student |
| `/api/admin/teacher-assignments/` | `GET`, `POST` | Admin | Assign teachers to class-subject pairs |
| `/api/admin/teacher-assignments/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Admin | Manage one assignment |
| `/api/admin/results/` | `GET` | Admin | View all results |
| `/api/admin/results/{id}/approve/` | `POST` | Admin | Approve submitted result |

### Teacher

| Endpoint | Method | Required role | Purpose |
| --- | --- | --- | --- |
| `/api/teacher/dashboard/` | `GET` | Teacher | Teacher result and assignment counts |
| `/api/teacher/assignments/` | `GET` | Teacher | View own class-subject assignments |
| `/api/teacher/assessment-setups/` | `GET`, `POST` | Teacher | List or create own assessment setups |
| `/api/teacher/assessment-setups/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Teacher | Manage own assessment setup |
| `/api/teacher/assessment-components/` | `GET`, `POST` | Teacher | List or create components for own setups |
| `/api/teacher/assessment-components/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Teacher | Manage one component |
| `/api/teacher/results/` | `GET`, `POST` | Teacher | List or create own results |
| `/api/teacher/results/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Teacher | Manage one own result |
| `/api/teacher/results/{id}/submit/` | `POST` | Teacher | Submit result for admin approval |

### Example: Create Class

```json
{
  "name": "Form 1A"
}
```

### Example: Create Student

```json
{
  "student_id": "SHS001",
  "full_name": "Kwame Mensah",
  "school_class": 1
}
```

### Example: Create Teacher Assignment

```json
{
  "teacher": 2,
  "school_class": 1,
  "subject": 1
}
```

### Common Errors

Unauthenticated:

```json
{
  "detail": "Authentication credentials were not provided."
}
```

Wrong role:

```json
{
  "detail": "Only admin users can access this resource."
}
```

Teacher trying to approve a result:

```json
{
  "non_field_errors": [
    "Teachers cannot approve results."
  ]
}
```
