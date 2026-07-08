# Student Results Management System

Phase 1 scaffold for a Vue + Django student results management system.

## Structure

```text
student-result-system/
├── backend/
│   ├── config/
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── package.json
│   └── .env.example
└── docs/
    └── API.md
```

## Backend

The backend uses Django, Django REST Framework, Simple JWT, django-cors-headers, psycopg, and django-environ.

Created Django apps:

- `accounts`: custom email-based user model with `admin` and `teacher` roles
- `academics`: classes, subjects, students, and teacher assignments later
- `results`: assessment setup, scores, result calculation, and approvals later
- `bots`: Telegram now and WhatsApp later
- `pdfs`: approved result slip PDF generation

```bash
cd backend
source .venv/bin/activate
cp .env.example .env
python manage.py runserver
```

Do not run `python manage.py migrate` yet. The custom User model migration exists, but Phase 3 will configure PostgreSQL before tables are created.

## PostgreSQL

The backend reads database settings from `backend/.env`:

```text
DB_NAME=student_results
DB_USER=user
DB_PASSWORD=
DB_HOST=
DB_PORT=5432
```

Install and start PostgreSQL locally before running migrations. On macOS with Homebrew, a common setup is:

```bash
brew install postgresql@16
brew services start postgresql@16
/opt/homebrew/opt/postgresql@16/bin/createdb student_results
```

This project currently uses the Homebrew local socket setup:

- `DB_USER=user`
- `DB_PASSWORD=` left blank
- `DB_HOST=` left blank

If your local PostgreSQL user, password, or host is different, update `backend/.env` before migrating.

## Local Test Users

Phase 4 adds a seed command for the MVP auth users:

```bash
python manage.py seed_auth_users
```

Credentials:

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@example.com` | `password` |
| Teacher | `teacher@example.com` | `password` |

Auth endpoints:

- `POST /api/auth/login/`
- `POST /api/auth/logout/`
- `GET /api/auth/me/`
- `POST /api/auth/refresh/`

## Phase 5 Backend API

Implemented model/API foundations:

- Classes, subjects, students, and teacher assignments
- Assessment setups and components
- Results and result component scores
- Bot access logs
- Admin dashboard counts
- Teacher dashboard counts
- Admin CRUD routes
- Teacher filtered routes
- Result approval route

Run checks and tests:

```bash
cd backend
source .venv/bin/activate
python manage.py check
python manage.py test accounts academics results
```

## Frontend

The frontend uses Vue 3, Vite, Pinia, Vue Router, Axios, and Bootstrap 5.

```bash
cd frontend
cp .env.example .env
npm run dev
```

Local URLs:

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`

## Phase 6 Frontend Shell

Created the frontend application structure:

- `src/components`
- `src/layouts`
- `src/router`
- `src/stores`
- `src/services`
- `src/views/auth`
- `src/views/admin`
- `src/views/teacher`

Phase 6 includes the Bootstrap app shell, route structure, placeholder views, Pinia registration, Axios API service setup, and Lucide Vue icons. Authentication behavior, localStorage persistence, token headers, and route guards come in Phase 7.

Frontend check:

```bash
cd frontend
npm run build
```

## Phase 7 Frontend Auth

Implemented:

- Login form connected to `POST /api/auth/login/`
- Pinia auth store with MVP localStorage persistence
- Axios bearer token headers
- Expired or invalid token cleanup on `401`
- Admin and teacher route guards
- Role-based redirects after login
- Logout button that clears local state and calls `POST /api/auth/logout/`

Browser checks:

- Admin login: `admin@example.com` / `password` redirects to `/admin/dashboard`
- Teacher login: `teacher@example.com` / `password` redirects to `/teacher/dashboard`
- Logged-out users visiting `/admin/dashboard` or `/teacher/dashboard` are redirected to `/login`
- Teachers cannot stay on `/admin/*`
- Admins cannot stay on `/teacher/*`

## Phase 8 Admin Screens

Implemented admin frontend screens:

- Dashboard loads live backend counts
- Teachers CRUD
- Classes CRUD
- Subjects CRUD
- Students CRUD with class selection
- Teacher assignments read-only list
- Results approval list with approve action

Teacher assignment create/edit controls are intentionally left for Phase 9.

Checks:

```bash
cd frontend
npm run build

cd ../backend
source .venv/bin/activate
python manage.py check
python manage.py test accounts academics results
```

## Phase 9 Teacher Assignment System

Implemented:

- Admin create/edit/delete teacher assignments
- Assignment form loads active teachers, classes, and subjects
- Duplicate assignment errors are shown from the backend
- Teacher dashboard loads live assignment and result counts
- Teacher dashboard shows assigned class-subject cards
- Backend tests cover assignment create, update, delete, and teacher-only filtering

Browser checks:

- Create a class and subject if needed
- Visit `/admin/teacher-assignments`
- Assign `Mr Mensah` to `Form 1A` and `Mathematics`
- Log out and log in as `teacher@example.com` / `password`
- Confirm only that assigned class-subject appears on `/teacher/dashboard`

## Phase 10 Teacher Assessment Setup

Implemented:

- Teacher assessment setup screen
- Teacher can choose only assigned class-subject combinations
- Term and academic year fields
- Raw exam maximum mark
- Default CA component maximum marks:
  - Individual work
  - Mid-term
  - Practicals
  - Group project
- Assessment setup create/edit/delete
- Component create/update tied to the teacher's own setup
- Backend tests for component creation and ownership protection

Browser checks:

- Log in as `teacher@example.com` / `password`
- Visit `/teacher/assessment-setup`
- Select an assigned class-subject
- Enter `First Term`, `2026/2027`
- Enter component max marks `20`, `40`, `30`, `10`
- Enter exam max `80`
- Save and confirm the setup appears in the table

## Phase 11 Teacher Raw Score Entry

Implemented:

- Teacher result entry screen
- Teacher can select an assessment setup
- Students load only from the selected assigned class
- Teacher can enter raw scores for each CA component
- Teacher can enter raw exam score
- Component scores are validated against component maximum marks
- Exam score is validated against raw exam maximum
- Scores save as draft results
- Backend endpoints protect teacher ownership for student/result/component score access

Calculation fields intentionally remain at their defaults in this phase. Phase 12 adds the centralized result calculation service for CA /50, exam /50, final /100, and grade.

Browser checks:

- Log in as `teacher@example.com` / `password`
- Visit `/teacher/results/entry`
- Select the assessment setup created in Phase 10
- Enter sample scores:
  - Individual work: `16`
  - Mid-term: `30`
  - Practicals: `24`
  - Group project: `8`
  - Exam: `64`
- Save draft scores
- Confirm success message appears

## Phase 12 Result Calculation Service

Implemented:

- Centralized `ResultCalculationService`
- Raw CA total calculation
- Raw CA maximum calculation
- CA conversion to `/50`
- Exam conversion to `/50`
- Final total out of `100`
- Grade calculation
- Automatic recalculation when results or component scores are saved
- Result entry table now displays calculated values after save
- Backend tests for the project sample and grade boundaries

Sample expected result:

- Individual work: `16 / 20`
- Mid-term: `30 / 40`
- Practicals: `24 / 30`
- Group project: `8 / 10`
- Exam: `64 / 80`
- Raw CA: `78 / 100`
- CA score: `39 / 50`
- Exam score: `40 / 50`
- Final total: `79 / 100`
- Grade: `B2`

## Phase 13 Result Approval Workflow

Implemented:

- Teacher can submit draft results from `/teacher/results`
- Submitted and approved results are locked from teacher score edits
- Teachers cannot submit incomplete results
- Admin can approve only submitted results
- Admin approval page supports submitted/draft/approved/all filters
- Result entry page disables submitted and approved result rows
- Backend tests cover draft submission, incomplete submission rejection, edit locking, and approval rules

Browser checks:

- Log in as `teacher@example.com` / `password`
- Save a complete draft result in `/teacher/results/entry`
- Go to `/teacher/results`
- Submit the draft result
- Log out and log in as `admin@example.com` / `password`
- Go to `/admin/results`
- Filter by `Submitted`
- Approve the submitted result

## Phase 14 Result Display and PDF Generation

Implemented:

- WeasyPrint PDF result slip service
- Approved-result PDF endpoint: `GET /api/results/{id}/pdf/`
- Approved student PDF endpoint: `GET /api/students/{student_id}/results/pdf/`
- PDF access restricted to authenticated users
- Teachers can download only their own approved results
- Draft and submitted results are not available as PDFs
- Admin and teacher result tables show a PDF download button for approved results
- Decimal-safe result calculation for scores and weights
- Backend tests for approved PDF download, draft blocking, and student result PDF lookup

macOS WeasyPrint native dependencies:

```bash
brew install glib pango libffi
```

Checks:

```bash
cd backend
source .venv/bin/activate
python manage.py check
python manage.py test pdfs

cd ../frontend
npm run build
```

Browser checks:

- Approve a result from `/admin/results`
- Filter by `Approved`
- Click `PDF`
- Confirm the browser downloads `SHS001_result_slip.pdf`
- Log in as `teacher@example.com` / `password`
- Visit `/teacher/results`
- Confirm approved results also expose the `PDF` button

## Phase 15 Telegram Bot Text Result

Implemented:

- `python-telegram-bot` polling dependency
- Telegram text lookup service for student result requests
- `/start` and `/help` instructions
- Student ID lookup by message text, for example `SHS001`
- Approved results only; draft/submitted results are hidden
- Short mobile-friendly result summary with subject, CA `/50`, exam `/50`, final `/100`, and grade
- Input normalization: trim spaces and convert Student ID to uppercase
- Basic invalid input handling
- PDF and DETAILS command detection with helpful next-phase messages
- Bot request logging in `BotAccessLog`
- Management command: `python manage.py run_telegram_bot`
- Backend tests for success, no approved result, not found, invalid input, `/start`, and PDF command detection

Setup:

```bash
cd backend
source .venv/bin/activate
pip install -r requirements.txt
```

Add your Telegram bot token to `backend/.env`:

```text
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
```

Run the bot locally:

```bash
python manage.py run_telegram_bot
```

You can also pass a token directly:

```bash
python manage.py run_telegram_bot --token your-telegram-bot-token
```

Checks:

```bash
cd backend
source .venv/bin/activate
python manage.py check
python manage.py test bots
python manage.py run_telegram_bot --help
```

Telegram checks:

- Send `/start`
- Send `SHS001`
- Confirm only approved results are returned
- Send an invalid message like `hello there`
- Continue to Phase 16 for `PDF SHS001` delivery

## Phase 16 Telegram Bot PDF Result Sending

Implemented:

- `PDF STUDENT_ID` command now generates and sends the official result slip PDF
- PDF generation reuses the same WeasyPrint service as the web download endpoint
- Only approved results are included in Telegram PDFs
- Missing students and students without approved results return helpful text responses
- PDF requests are logged in `BotAccessLog` with `response_type = pdf`
- Telegram sends the result slip as a document named like `SHS001_result_slip.pdf`
- Bot tests verify PDF bytes, filename, success logging, and unapproved-result hiding

Run the bot:

```bash
cd backend
source .venv/bin/activate
python manage.py run_telegram_bot --connect-timeout 60 --read-timeout 60
```

Checks:

```bash
cd backend
source .venv/bin/activate
python manage.py check
python manage.py test bots
python manage.py run_telegram_bot --help
```

Telegram checks:

- Send `/start`
- Send `PDF SHS001`
- Confirm Telegram receives `SHS001_result_slip.pdf`
- Try a student without approved results and confirm no PDF is sent

## Phase 17 Testing and Debugging

Verified:

- Django system check passes
- Full backend test suite passes: `32` tests across `accounts`, `academics`, `results`, `bots`, and `pdfs`
- No pending migrations
- Frontend production build passes
- Telegram bot command help loads

Fixes:

- Admin result approval button now enables only for `submitted` results
- Draft and approved rows no longer present an actionable approve control

Checks:

```bash
cd backend
source .venv/bin/activate
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test accounts academics results bots pdfs

cd ../frontend
npm run build
```

Manual smoke checks:

- Admin login: `admin@example.com` / `password`
- Teacher login: `teacher@example.com` / `password`
- Teacher can create/save draft scores
- Teacher can submit complete draft results
- Admin can approve submitted results only
- Approved result PDFs download from the web UI
- Telegram responds to `SHS001`
- Telegram sends a PDF for `PDF SHS001`

## Phase 18 Deployment Guidance

Implemented deployment readiness:

- Added `gunicorn` for production WSGI serving
- Added `whitenoise` for Django static files
- Added optional `DATABASE_URL` support
- Added production security env switches
- Added `CSRF_TRUSTED_ORIGINS`
- Added `STATIC_ROOT` and compressed manifest static storage
- Ignored generated `backend/staticfiles/`

Backend production environment:

```text
SECRET_KEY=strong-random-production-secret
DEBUG=False
ALLOWED_HOSTS=api.your-domain.com
CORS_ALLOWED_ORIGINS=https://your-frontend-domain.com
CSRF_TRUSTED_ORIGINS=https://api.your-domain.com,https://your-frontend-domain.com
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
DATABASE_URL=postgres://user:password@host:5432/database
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
```

Backend build/start commands:

```bash
cd backend
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

Backend system packages needed for PDF generation:

```bash
# macOS
brew install glib pango libffi

# Linux server package names vary by host, but WeasyPrint needs the Pango/Cairo stack.
# Common packages include pango, cairo, gdk-pixbuf, libffi, and shared-mime-info.
```

Frontend production environment:

```text
VITE_API_BASE_URL=https://api.your-domain.com/api
```

Frontend build command:

```bash
cd frontend
npm install
npm run build
```

Deploy `frontend/dist/` as a static site.

Telegram process:

```bash
cd backend
python manage.py run_telegram_bot --connect-timeout 60 --read-timeout 60
```

For the MVP, run the Telegram bot as a separate always-on worker process. For a public production launch, webhooks are usually preferred over polling when your host supports a public HTTPS endpoint.

Deployment checklist:

- Create a production PostgreSQL database
- Set backend environment variables
- Set frontend `VITE_API_BASE_URL`
- Run backend migrations
- Run `collectstatic`
- Start the backend with Gunicorn
- Deploy frontend `dist`
- Start the Telegram worker
- Create/seed production admin user
- Test login, result approval, web PDF download, `SHS001`, and `PDF SHS001`

Verification before deploy:

```bash
cd backend
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test accounts academics results bots pdfs
python manage.py collectstatic --noinput

cd ../frontend
npm run build
```

## Phase 19 Future WhatsApp Integration Prep

Implemented architecture prep:

- Added shared `StudentResultLookupService`
- Kept `TelegramTextResultService` as a thin Telegram wrapper
- Added `WhatsAppResultService` as a future WhatsApp wrapper
- Both wrappers reuse the same approved-result lookup logic
- Both wrappers reuse the same text formatting and PDF generation rules
- Bot access logs now support proving the same lookup flow under `platform = whatsapp`
- Added future WhatsApp environment placeholders to `backend/.env.example`

Not implemented yet:

- No Twilio account integration
- No Meta WhatsApp Cloud API integration
- No public WhatsApp webhook endpoint
- No temporary public media URL storage for WhatsApp PDFs

Future WhatsApp flow:

1. Provider sends a webhook to Django.
2. Django verifies the provider signature or verify token.
3. Webhook extracts sender phone number and message text.
4. `WhatsAppResultService.handle_message(message, chat_id=phone_number)` handles lookup.
5. For text replies, provider sends `reply.text`.
6. For PDF replies, backend stores the generated PDF in secure temporary storage.
7. Provider sends the temporary PDF URL as WhatsApp media.
8. Temporary PDF expires or is deleted.

Future provider environment examples:

```text
WHATSAPP_PROVIDER=twilio
WHATSAPP_WEBHOOK_VERIFY_TOKEN=change-me
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_WHATSAPP_FROM=

META_WHATSAPP_ACCESS_TOKEN=
META_WHATSAPP_PHONE_NUMBER_ID=
```

Checks:

```bash
cd backend
source .venv/bin/activate
python manage.py check
python manage.py test bots
python manage.py test accounts academics results bots pdfs
```

## Phase 20 Future AI Comments and Performance Insights Prep

Implemented architecture prep:

- Added `ResultInsightService`
- Builds performance insights only from approved database results
- Generates deterministic rule-based subject comments
- Generates deterministic overall performance comments
- Builds future AI prompt context from verified approved data
- Prompt context includes a guardrail instruction: do not invent scores, grades, subjects, student details, or causes
- Added future AI environment placeholders to `backend/.env.example`

Not implemented yet:

- No AI provider SDK
- No AI API calls
- No generated comments saved to the database
- No student-facing AI explanations
- No class performance AI summaries

Important AI rule:

AI must only format, explain, or summarize verified approved result data. The database remains the source of truth for scores, grades, student identity, class, subject, term, and academic year.

Future AI environment examples:

```text
AI_PROVIDER=
AI_API_KEY=
AI_MODEL=
```

Checks:

```bash
cd backend
source .venv/bin/activate
python manage.py check
python manage.py test results
python manage.py test accounts academics results bots pdfs
```
