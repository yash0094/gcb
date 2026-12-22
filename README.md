# Global Career Bureau website

"Live Your Dreams With Career". Built with Django (Python).

## Run it on your computer

1. Install Python 3.12 or newer.
2. Open a terminal in this folder and type: `pip install -r requirements.txt`
3. Type: `python start.py`, create your admin login, then open http://127.0.0.1:8000

The six advertised jobs are added as **pending review**, so visitors cannot see them yet. In the admin panel, for each one:

1. Enter the real employer name and check the employer.
2. Enter the MEA Recruiting Agent (RC) number in Site settings. All six jobs are outside India, so they cannot be published without it.
3. Fill in any missing city, pay and employment terms, then tick the job and choose "Approve and publish".

## Daily work in the admin panel (/admin/)

| Task | Where |
|---|---|
| Company email, phone, address, fees, refunds | Site settings |
| Verify a new employer | Employer profiles, tick, "Verify" |
| Approve a job | Job listings, tick, "Approve and publish" |
| Review applications and resumes | Applications |
| Confirm a counselling booking | Appointments, tick, "Confirm" |
| Read enquiries | Enquiries section |
| Publish articles, FAQs, team members | Content section |
| Replace photos | Site images |
| Handle a data deletion request | Data requests: verify identity, then "Permanently erase" (main admin only) |

To add staff: Users, add the person, tick "Staff status", then give one group:
Recruiter, Counsellor, Enquiry desk or Content editor.

## Before going live

- [ ] Fill in Site settings: legal name, contact details, fees, refunds, grievance officer.
- [ ] Have a lawyer review the four policy pages, then tick "legal pages reviewed".
- [ ] Overseas jobs: get India's MEA Recruiting Agent registration first, then enter the number.
- [ ] Set up email (see `.env.example`).
- [ ] Use paid hosting with a persistent disk, so resumes are not lost.
- [ ] Add virus scanning for uploaded files, or scan each resume before opening it.
- [ ] Set up daily backups of the database and the data folder.
- [ ] Once a month: `python manage.py purge_old_data` (preview), then add `--apply`.

## Put it online (Render)

1. Upload this folder to a new GitHub repository.
2. In Render: New, then Blueprint, and pick the repository.
3. Enter `ADMIN_EMAIL` and a strong `ADMIN_PASSWORD` when asked.

`render.yaml` is set for a free preview only. Read the notes at the top of that file.
For your own domain, set `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` and `SITE_URL`.

## Check that everything still works

`python manage.py test tests`

## Not included yet

- Email confirmation of new accounts, so always confirm a person owns an email before acting on a data request
- CAPTCHA. A hidden-field trap and rate limits stop simple bots, not determined ones
- Two-step sign-in for staff
- Online payments
- Newsletter sending (opt-ins are recorded only)

## Folders

| Folder | What it holds |
|---|---|
| `accounts` | sign up, sign in, profiles, resumes |
| `careers` | jobs and applications |
| `enquiries` | contact forms and bookings |
| `content` | services, destinations, articles |
| `core` | home page, settings, starting content |
| `templates`, `static` | design |

Photos load from Unsplash. Fonts: Newsreader and Schibsted Grotesk. Icons: Lucide.
