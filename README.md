# Carpentry Workshop

A business website for a carpenter making custom furniture: portfolio, services, customer reviews and an inquiry form with booking of a measurement visit. The site content is in Polish.

Demo: https://kuriozum.bieda.it/pracownia-stolarska/

![Home page](docs/strona.png)

## Features

- Portfolio gallery grouped by category
- Services with starting prices
- Customer reviews and average rating
- Inquiry form with an attachment (sent by e-mail, never stored on the server)
- Booking of a measurement visit from available time slots
- Calendar of visits as an .ics feed for subscribing on a phone
- Quick contact: phone, e-mail, WhatsApp
- Five visual themes to choose from
- Privacy policy filled in with the company's details
- Automatic removal of old inquiries: the `delete_old_inquiries` command deletes inquiries older than `INQUIRY_RETENTION_DAYS` (12 months by default) and is meant to be run from cron

## Admin panel

The site is fully configurable and built as a ready-made solution for carpenters. All content is managed in the admin panel, with no code changes:

- company details: name, tax ID (NIP), address, opening hours, phone, e-mail, WhatsApp
- links to Facebook, Instagram and Google Maps
- hero photo, owner photo, "About me" text, number of projects and warranty years
- site theme
- services and portfolio projects with photos, order and visibility
- working hours, days off, visit length, travel buffer and booking range
- customer inquiries with their status

![Admin panel](docs/panel.png)

## Tech stack

- Backend: Python 3.13, Django 6.1, Django REST Framework, PostgreSQL 18
- Frontend: HTML, CSS, JavaScript (ES modules), no build step
- Deployment: Docker Compose, gunicorn, nginx

## Project structure

```
backend/
  config/      settings and routing
  core/        company details and site settings (SiteConfig)
  portfolio/   projects and services
  booking/     inquiries, visit slots, .ics calendar
  */tests/     tests for each app (pytest)
  tests/       admin panel tests
  e2e/         browser tests of the inquiry form (Playwright)
frontend/      static site, themes in css/themes/
dev_server.py  local server: frontend and API under one address
```

## Environment variables

Server configuration lives in `.env`, with a template in `.env.example`.

| Variable | Description |
| --- | --- |
| `DJANGO_SECRET_KEY` | application secret key |
| `DJANGO_DEBUG` | debug mode, `False` in production |
| `DJANGO_ALLOWED_HOSTS` | domains the site is served on |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | trusted origins for forms, e.g. `https://example.com` |
| `DJANGO_SCRIPT_NAME` | path prefix when the site runs under a sub-path |
| `DJANGO_NUM_PROXIES` | number of proxies in front of the application |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | database access |
| `DEFAULT_FROM_EMAIL` | sender of outgoing e-mails |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS` | SMTP server |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP credentials |
| `INQUIRY_RETENTION_DAYS` | days after which inquiries are deleted (default 365) |

## Tests

Over 80 tests with pytest:

- **unit** (`test_models.py`, `test_slots.py`, `test_ical.py`, `test_commands.py`): available slot calculation, .ics calendar, image processing, data validation, removal of old inquiries
- **API** (`test_api.py`, `test_admin.py`): inquiry form, e-mail sending, bookings, projects, services, site settings, admin panel
- **end-to-end** (`e2e/test_inquiry_form.py`, Playwright): submitting the form in a browser, including error handling

## License

All rights reserved. The code is published for viewing only.
