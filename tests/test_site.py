"""End-to-end checks of the public site, accounts, jobs, enquiries and the admin panel."""
import io
import re
import zipfile
from datetime import timedelta
from html.parser import HTMLParser

from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import CandidateProfile, EmployerProfile, User
from careers.models import Application, JobListing
from content.models import Article, Destination
from core.models import SiteSettings
from enquiries.models import (Appointment, ContactEnquiry, DataRequest, EducationEnquiry, EmployerEnquiry,
                              PartnerEnquiry, ServiceRequest)

PASSWORD = "Str0ng-passphrase-42"


def pdf(name="cv.pdf", body=b"%PDF-1.4\nsample\n%%EOF"):
    return SimpleUploadedFile(name, body, content_type="application/pdf")


def docx(name="cv.docx", extra=None):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("word/document.xml", "<w/>")
        if extra:
            archive.writestr(extra, "x")
    return SimpleUploadedFile(name, buffer.getvalue())


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = set(), set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("href") is not None:
            self.links.add(attrs["href"])
        if tag == "form" and (attrs.get("method") or "get").lower() == "get" and attrs.get("action"):
            self.links.add(attrs["action"])


# Made-up jobs for these tests only. They live in the temporary test database, never on the site.
# industry, title, city, type, mode, level, salary (INR a year, or None)
SAMPLES = [
    ("it", "Software Developer", "Bengaluru", "full_time", "hybrid", "entry", (400000, 600000)),
    ("finance", "Financial Analyst", "Mumbai", "full_time", "onsite", "mid", (900000, 1300000)),
    ("engineering", "Mechanical Design Engineer", "Pune", "full_time", "onsite", "mid", (700000, 1000000)),
    ("healthcare", "Staff Nurse", "Chennai", "full_time", "onsite", "entry", None),
    ("management", "Project Manager", "Hyderabad", "full_time", "hybrid", "senior", (1800000, 2400000)),
    ("marketing", "Digital Marketing Executive", "Bengaluru", "full_time", "remote", "entry", (350000, 500000)),
    ("sales", "Business Development Manager", "Delhi", "full_time", "hybrid", "mid", None),
    ("hospitality", "Guest Relations Associate", "Goa", "temporary", "onsite", "entry", (300000, 380000)),
    ("education", "Academic Coordinator", "Mysuru", "full_time", "onsite", "mid", (500000, 700000)),
    ("administration", "Office Administrator", "Kochi", "part_time", "onsite", "entry", None),
    ("design", "Product Design Intern", "Bengaluru", "internship", "remote", "entry", (180000, 240000)),
    ("operations", "Operations Lead", "Ahmedabad", "contract", "onsite", "lead", (2000000, 2800000)),
]


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=io.StringIO())
        for industry, title, city, job_type, mode, level, salary in SAMPLES:
            JobListing.objects.create(
                title=title, employer_name="Test Employer", industry=industry, city=city, job_type=job_type,
                work_mode=mode, experience_level=level, experience_requirement=level,
                salary_min=salary[0] if salary else None, salary_max=salary[1] if salary else None,
                description="Test description.", requirements="Test requirement", status="published")

    def setUp(self):
        cache.clear()

    def make_user(self, email, role=User.Role.CANDIDATE, name="Asha Rao"):
        user = User.objects.create_user(email, PASSWORD, full_name=name, role=role)
        if role == User.Role.CANDIDATE:
            CandidateProfile.objects.create(user=user)
        return user

    def make_employer(self, email="hr@example.com", status="approved"):
        user = self.make_user(email, User.Role.EMPLOYER, "Ravi Kumar")
        return EmployerProfile.objects.create(user=user, company_name="Acme Test Ltd", location="Pune",
                                              contact_phone="1234567890", status=status)

    def make_job(self, **overrides):
        data = {"title": "QA Analyst", "employer_name": "Acme Test Ltd", "industry": "it", "city": "Pune",
                "experience_requirement": "1 year", "description": "Test software.", "requirements": "Care",
                "status": "published"}
        data.update(overrides)
        return JobListing.objects.create(**data)

    def client_for(self, user):
        client = Client()
        client.force_login(user)
        return client


class CrawlTests(Base):
    """Follow every internal link from the home page, as each kind of visitor."""

    def crawl(self, client, start=("/", "/sitemap.xml", "/robots.txt")):
        queue, seen, broken, anchors = list(start), set(), [], []
        while queue:
            url = queue.pop()
            if url in seen:
                continue
            seen.add(url)
            response = client.get(url, follow=True)
            if response.status_code != 200:
                broken.append((url, response.status_code))
                continue
            if "text/html" not in response.get("Content-Type", ""):
                continue
            html = response.content.decode()
            self.assertNotIn("{{", html, url)
            self.assertNotIn("{%", html, url)
            parser = Links()
            parser.feed(html)
            for href in parser.links:
                if href.startswith("#"):
                    if href != "#" and href[1:] not in parser.ids:
                        anchors.append((url, href))
                    continue
                self.assertNotIn(href, ("", "#"), f"dead link on {url}")
                if href.startswith("?"):
                    href = url.split("?")[0] + href
                if href.startswith("/") and not href.startswith("/account/export"):
                    queue.append(href)
        self.assertEqual(broken, [])
        self.assertEqual(anchors, [])
        return seen

    def test_anonymous(self):
        seen = self.crawl(Client())
        for path in ["/", "/about/", "/about/mission-and-vision/", "/about/leadership/", "/careers/", "/education/",
                     "/career-counselling/", "/corporate-solutions/", "/global-opportunities/",
                     "/professional-development/", "/recruitment/", "/contact/", "/faq/", "/resources/",
                     "/book-a-consultation/", "/hire-with-gcb/", "/partner-with-us/", "/privacy-policy/",
                     "/terms-and-conditions/", "/cookie-policy/", "/disclaimer/", "/privacy-request/"]:
            self.assertIn(path, seen, f"{path} is not reachable by clicking")
        self.assertEqual(len([u for u in seen if u.startswith("/education/") and u != "/education/enquiry/"
                              and Destination.objects.filter(slug=u.strip("/").split("/")[-1]).exists()]), 8)

    def test_candidate(self):
        self.crawl(self.client_for(self.make_user("c@example.com")))

    def test_employer(self):
        employer = self.make_employer()
        job = self.make_job(employer=employer)
        Application.objects.create(job=job, candidate=self.make_user("c2@example.com"), resume="resumes/x.pdf",
                                   resume_name="x.pdf", consent_at=timezone.now())
        client = self.client_for(employer.user)
        html = client.get("/account/employer/").content.decode()
        self.assertIn("Asha Rao", html)
        application = Application.objects.get()
        self.assertEqual(client.get(reverse("careers:employer_application", args=[application.pk])).status_code, 200)
        self.assertEqual(client.get(reverse("careers:job_new")).status_code, 200)
        self.assertEqual(client.get(reverse("careers:job_edit", args=[job.pk])).status_code, 200)


class PageTests(Base):
    def test_home_has_required_content(self):
        html = Client().get("/").content.decode()
        for text in ["Find your next job with Global Career Bureau.", "Browse jobs", "Search open jobs",
                     "Join our WhatsApp group for new openings.", "Other services",
                     "Your Next Chapter Starts Here.", "application/ld+json"]:
            self.assertIn(text, html)

    def test_security_headers(self):
        response = Client().get("/")
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertIn("default-src 'self'", response["Content-Security-Policy"])

    def test_no_inline_script_or_style_on_public_pages(self):
        for url in ["/", "/careers/", "/contact/", "/book-a-consultation/"]:
            html = Client().get(url).content.decode()
            self.assertIsNone(re.search(r"\sstyle=", html), url)
            self.assertIsNone(re.search(r"<script(?![^>]*(src=|ld\+json))", html), url)

    def test_preview_mode(self):
        with override_settings(PREVIEW=True):
            response = Client().get("/")
        self.assertEqual(response["X-Robots-Tag"], "noindex, nofollow")
        self.assertIn("Preview site for testing", response.content.decode())
        response = Client().get("/")
        self.assertNotIn("X-Robots-Tag", response)
        self.assertNotIn("Preview site for testing", response.content.decode())

    def test_404(self):
        response = Client().get("/no-such-page/")
        self.assertEqual(response.status_code, 404)
        self.assertIn("could not find that page", response.content.decode())

    def test_article_search(self):
        article = Article.objects.published().first()
        html = Client().get("/resources/", {"q": article.title[:12]}).content.decode()
        self.assertIn(article.title, html)
        self.assertIn("No articles match", Client().get("/resources/", {"q": "zzzzqqq"}).content.decode())


class JobTests(Base):
    def titles(self, **params):
        response = Client().get("/careers/", params)
        self.assertEqual(response.status_code, 200)
        return {job.title for job in response.context["page"].paginator.object_list}

    def test_filters(self):
        self.assertEqual(len(self.titles()), 12)
        self.assertEqual(self.titles(industry="healthcare"), {"Staff Nurse"})
        self.assertEqual(self.titles(q="nurse"), {"Staff Nurse"})
        self.assertIn("Software Developer", self.titles(location="bengaluru"))
        self.assertEqual(self.titles(job_type="internship"), {"Product Design Intern"})
        self.assertEqual(self.titles(experience="lead"), {"Operations Lead"})
        self.assertIn("Digital Marketing Executive", self.titles(mode="remote"))
        self.assertEqual(self.titles(salary_min=1900000), {"Project Manager", "Operations Lead"})
        self.make_job(title="Monthly paid", salary_min=200000, salary_max=200000, salary_period="month")
        self.assertIn("Monthly paid", self.titles(salary_min=2000000))
        self.assertEqual(len(self.titles(industry="not-real", salary_min="abc")), 13)

    def test_hidden_listings(self):
        draft = self.make_job(title="Draft", status="draft")
        old = self.make_job(title="Old", closing_date=timezone.localdate() - timedelta(days=1))
        pending = self.make_job(title="Unverified", employer=self.make_employer(status="pending"))
        for job in (draft, old, pending):
            self.assertEqual(Client().get(job.get_absolute_url()).status_code, 404, job.title)
            self.assertNotIn(job.title, self.titles())

    def test_job_has_structured_data(self):
        real = self.make_job()
        self.assertIn("JobPosting", Client().get(real.get_absolute_url()).content.decode())

    def test_new_site_has_no_job_listings(self):
        JobListing.objects.all().delete()
        call_command("seed", stdout=io.StringIO())
        self.assertFalse(JobListing.objects.exists())
        html = Client().get("/careers/").content.decode()
        self.assertIn("No openings are listed right now", html)
        self.assertNotIn("match these filters", html)
        self.assertIn("No openings are published right now", Client().get("/").content.decode())

    def test_overseas_job_needs_mea_registration(self):
        job = self.make_job(title="Abroad", country="United Arab Emirates", status="pending")
        admin_client = self.client_for(User.objects.create_superuser("a@example.com", PASSWORD, full_name="Admin"))
        data = {"action": "publish", "_selected_action": [job.pk]}
        admin_client.post("/admin/careers/joblisting/", data, follow=True)
        job.refresh_from_db()
        self.assertEqual(job.status, "pending")
        settings = SiteSettings.load()
        settings.mea_rc_number = "TEST-RC"
        settings.save()
        admin_client.post("/admin/careers/joblisting/", data, follow=True)
        job.refresh_from_db()
        self.assertEqual(job.status, "published")

    def test_employer_job_goes_to_review(self):
        employer = self.make_employer()
        client = self.client_for(employer.user)
        response = client.post(reverse("careers:job_new"), {
            "title": "Backend Developer", "industry": "it", "city": "Pune", "country": "India",
            "job_type": "full_time", "work_mode": "hybrid", "experience_level": "mid",
            "experience_requirement": "3 years", "salary_currency": "INR", "salary_period": "year",
            "description": "Build services.", "requirements": "Python", "how_to_apply": "Apply here.",
        })
        self.assertRedirects(response, "/account/employer/")
        job = JobListing.objects.get(title="Backend Developer")
        self.assertEqual((job.status, job.employer, job.employer_name), ("pending", employer, "Acme Test Ltd"))
        self.assertNotIn("Backend Developer", self.titles())
        client.post(reverse("careers:job_close", args=[job.pk]))
        job.refresh_from_db()
        self.assertEqual(job.status, "closed")

    def test_unverified_employer_cannot_post(self):
        employer = self.make_employer(status="pending")
        client = self.client_for(employer.user)
        self.assertRedirects(client.get(reverse("careers:job_new")), "/account/employer/")


class ApplicationTests(Base):
    def setUp(self):
        super().setUp()
        self.employer = self.make_employer()
        self.job = self.make_job(employer=self.employer)
        self.user = self.make_user("c@example.com")
        self.client = self.client_for(self.user)
        self.url = reverse("careers:apply", args=[self.job.pk])

    def test_apply_view_and_withdraw(self):
        response = self.client.post(self.url, {"resume": pdf(), "consent": "on", "cover_note": "Hello"})
        self.assertRedirects(response, "/account/profile/")
        application = Application.objects.get()
        self.assertNotIn("cv", application.resume.name)  # random name on disk
        self.assertEqual(len(mail.outbox), 3)  # candidate, employer and staff (contact email)
        resume_url = reverse("accounts:application_resume", args=[application.pk])

        self.assertEqual(Client().get(resume_url).status_code, 302)
        self.assertEqual(self.client_for(self.make_user("other@example.com")).get(resume_url).status_code, 404)
        stranger = self.make_employer("other-hr@example.com")
        self.assertEqual(self.client_for(stranger.user).get(resume_url).status_code, 404)
        staff = self.make_user("staff@example.com", User.Role.STAFF)
        staff.is_staff = True
        staff.save()
        self.assertEqual(self.client_for(staff).get(resume_url).status_code, 404)

        for allowed in (self.user, self.employer.user):
            response = self.client_for(allowed).get(resume_url)
            self.assertEqual(response.status_code, 200)
            self.assertIn("attachment", response["Content-Disposition"])
            self.assertTrue(b"".join(response.streaming_content).startswith(b"%PDF-"))

        employer_client = self.client_for(self.employer.user)
        detail = reverse("careers:employer_application", args=[application.pk])
        employer_client.post(detail, {"status": "shortlisted"})
        application.refresh_from_db()
        self.assertEqual(application.status, "shortlisted")

        self.client.post(reverse("careers:withdraw", args=[application.pk]))
        self.assertEqual(employer_client.get(resume_url).status_code, 404)
        self.assertIn("Withdrawn by the candidate", employer_client.get(detail).content.decode())

    def test_duplicate_application(self):
        self.client.post(self.url, {"resume": pdf(), "consent": "on"})
        self.client.post(self.url, {"resume": pdf(), "consent": "on"})
        self.assertEqual(Application.objects.count(), 1)

    def test_rejects_bad_files(self):
        bad = [
            pdf("cv.pdf", b"MZ this is a program"),
            SimpleUploadedFile("cv.exe", b"MZ"),
            pdf("cv.pdf", b"%PDF-" + b"0" * (5 * 1024 * 1024 + 1)),
            docx(extra="word/vbaProject.bin"),
            SimpleUploadedFile("cv.docx", b"not a zip"),
        ]
        for upload in bad:
            response = self.client.post(self.url, {"resume": upload, "consent": "on"})
            self.assertEqual(response.status_code, 200, upload.name)
            self.assertTrue(response.context["form"].errors.get("resume"), upload.name)
        self.assertEqual(Application.objects.count(), 0)

    def test_consent_and_resume_required(self):
        response = self.client.post(self.url, {"cover_note": ""})
        self.assertEqual(set(response.context["form"].errors), {"resume", "consent"})

    def test_saved_profile_resume(self):
        response = self.client.post("/account/profile/", {"full_name": "Asha R", "new_resume": docx()})
        self.assertRedirects(response, "/account/profile/")
        profile = CandidateProfile.objects.get(user=self.user)
        self.assertEqual(profile.resume_name, "cv.docx")
        self.client.post(self.url, {"use_saved": "on", "consent": "on"})
        application = Application.objects.get()
        self.assertEqual(application.resume_name, "cv.docx")
        self.assertNotEqual(application.resume.name, profile.resume.name)
        url = reverse("accounts:profile_resume", args=[profile.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client_for(self.employer.user).get(url).status_code, 404)

    def test_employer_cannot_apply(self):
        self.assertEqual(self.client_for(self.employer.user).get(self.url).status_code, 403)


class AccountTests(Base):
    def register(self, **overrides):
        data = {"full_name": "Meera Nair", "email": "Meera@Example.com", "password1": PASSWORD,
                "password2": PASSWORD, "adult": "on", "consent": "on", "form_ts": self.stamp()}
        data.update(overrides)
        return Client().post("/account/register/candidate/", data)

    def stamp(self):
        return Client().get("/account/register/candidate/").context["form"]["form_ts"].value()

    def test_candidate_registration(self):
        self.assertRedirects(self.register(), "/account/profile/")
        user = User.objects.get(email="meera@example.com")
        self.assertTrue(user.password.startswith("pbkdf2_"))
        self.assertIsNotNone(user.consent_at)

    def test_registration_rules(self):
        for overrides, field in [({"adult": ""}, "adult"), ({"consent": ""}, "consent"),
                                 ({"password1": "short", "password2": "short"}, "password1"),
                                 ({"password2": "Different-pass-99"}, "password2")]:
            response = self.register(**overrides)
            self.assertIn(field, response.context["form"].errors, overrides)
        self.register()
        self.assertIn("email", self.register().context["form"].errors)

    def test_employer_registration(self):
        response = Client().post("/account/register/employer/", {
            "full_name": "Ravi", "email": "r@example.com", "company_name": "Acme", "location": "Pune",
            "contact_phone": "999", "password1": PASSWORD, "password2": PASSWORD, "adult": "on", "consent": "on",
            "form_ts": self.stamp(),
        })
        self.assertRedirects(response, "/account/employer/")
        self.assertEqual(EmployerProfile.objects.get().status, "pending")

    def test_login_logout_and_open_redirect(self):
        self.make_user("c@example.com")
        client = Client()
        response = client.post("/account/login/?next=https://evil.example/", {
            "email": "C@example.com", "password": PASSWORD})
        self.assertEqual(response["Location"], "/account/")
        self.assertRedirects(client.post("/account/logout/"), "/")
        self.assertEqual(client.get("/account/profile/").status_code, 302)

    def test_login_throttle_and_admin_login_uses_it(self):
        response = Client().get("/admin/login/?next=/admin/")
        self.assertEqual(response["Location"], "/account/login/?next=%2Fadmin%2F")
        for _ in range(8):
            Client().post("/account/login/", {"email": "x@example.com", "password": "wrong"})
        self.assertEqual(Client().post("/account/login/",
                                       {"email": "x@example.com", "password": "wrong"}).status_code, 429)
        self.assertEqual(Client().post("/admin/login/", {"username": "x", "password": "y"}).status_code, 302)

    def test_repeated_successful_logins_are_not_blocked(self):
        self.make_user("c@example.com")
        for _ in range(12):
            response = Client().post("/account/login/", {"email": "c@example.com", "password": PASSWORD})
            self.assertEqual(response.status_code, 302)

    def test_password_reset(self):
        self.assertIn("not available yet", Client().get("/account/password-reset/").content.decode())
        self.make_user("c@example.com")
        with override_settings(EMAIL_CONFIGURED=True):
            response = Client().post("/account/password-reset/", {"email": "c@example.com"})
            self.assertRedirects(response, "/account/password-reset/sent/")
        link = re.search(r"http://127\.0\.0\.1:8000(/account/reset/\S+)", mail.outbox[0].body).group(1)
        client = Client()
        page = client.get(link, follow=True)
        client.post(page.redirect_chain[-1][0], {"new_password1": "Another-pass-77x",
                                                 "new_password2": "Another-pass-77x"})
        self.assertTrue(User.objects.get(email="c@example.com").check_password("Another-pass-77x"))

    def test_change_password(self):
        user = self.make_user("c@example.com")
        client = self.client_for(user)
        self.assertEqual(client.get("/account/password-change/").status_code, 200)
        response = client.post("/account/password-change/", {
            "old_password": PASSWORD, "new_password1": "Another-pass-77x", "new_password2": "Another-pass-77x"})
        self.assertRedirects(response, "/account/password-change/done/")
        user.refresh_from_db()
        self.assertTrue(user.check_password("Another-pass-77x"))

    def test_export_and_deletion_request(self):
        client = self.client_for(self.make_user("c@example.com"))
        data = client.get("/account/export/").json()
        self.assertEqual(data["account"]["email"], "c@example.com")
        client.post("/account/delete-request/")
        client.post("/account/delete-request/")
        self.assertEqual(DataRequest.objects.count(), 1)
        self.assertFalse(DataRequest.objects.get().identity_verified)  # staff must check

    def test_csrf_enforced(self):
        response = Client(enforce_csrf_checks=True).post("/contact/", {})
        self.assertEqual(response.status_code, 403)


class EnquiryTests(Base):
    common = {"name": "Kiran", "email": "kiran@example.com", "phone": "9999999999",
              "message": "Please help.", "consent": "on"}

    def cases(self):
        tomorrow = (timezone.localdate() + timedelta(days=2)).isoformat()
        return [
            ("/contact/", {"subject": "Hello"}, ContactEnquiry),
            ("/hire-with-gcb/", {"company": "Acme", "hiring_type": "permanent", "roles": "Analyst",
                                 "location": "Pune"}, EmployerEnquiry),
            ("/education/enquiry/", {"study_level": "postgraduate", "destination": "Canada"}, EducationEnquiry),
            ("/partner-with-us/", {"organisation": "Uni", "organisation_type": "university",
                                   "country": "India"}, PartnerEnquiry),
            ("/request-service/?service=development", {}, ServiceRequest),
            ("/book-a-consultation/", {"service": "interview", "preferred_date": tomorrow,
                                       "preferred_time": "10:00", "attendee": "minor"}, Appointment),
        ]

    def test_every_form_saves(self):
        for url, extra, model in self.cases():
            client = Client()
            self.assertEqual(client.get(url).status_code, 200, url)
            response = client.post(url, {**self.common, **extra, "form_ts": client.get(url).context["form"]["form_ts"].value()})
            errors = response.context["form"].errors if response.context else None
            self.assertEqual(response.status_code, 302, f"{url}: {errors}")
            obj = model.objects.get()
            self.assertIsNotNone(obj.consent_at)
            page = client.get("/thank-you/").content.decode()
            self.assertIn(obj.reference, page)
            self.assertIn("No confirmation email was sent", page)
        self.assertTrue(Appointment.objects.get().for_minor)
        self.assertEqual(ServiceRequest.objects.get().service_name, "Professional Development")

    def test_every_form_rejects_empty_and_bots(self):
        for url, extra, model in self.cases():
            cache.clear()
            client = Client()
            stamp = client.get(url).context["form"]["form_ts"].value()
            self.assertIn("consent", client.post(url, {"form_ts": stamp}).context["form"].errors, url)
            response = client.post(url, {**self.common, **extra, "form_ts": stamp, "website_url": "spam"})
            self.assertEqual(response.status_code, 200)
            response = client.post(url, {**self.common, **extra, "form_ts": "forged"})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(model.objects.count(), 0, url)

    def test_appointment_date_window(self):
        url, extra, _ = self.cases()[-1]
        client = Client()
        stamp = client.get(url).context["form"]["form_ts"].value()
        for days in (0, -3, 91):
            date = (timezone.localdate() + timedelta(days=days)).isoformat()
            response = client.post(url, {**self.common, **extra, "preferred_date": date, "form_ts": stamp})
            self.assertIn("preferred_date", response.context["form"].errors, days)

    def test_rate_limit(self):
        client = Client()
        codes = [client.post("/contact/", {}).status_code for _ in range(11)]
        self.assertEqual(codes[-1], 429)


class AdminTests(Base):
    def setUp(self):
        super().setUp()
        self.boss = User.objects.create_superuser("boss@example.com", PASSWORD, full_name="Boss")
        self.admin = self.client_for(self.boss)

    def test_every_admin_page_loads(self):
        from django.contrib import admin
        self.assertIn("Waiting for attention", self.admin.get("/admin/").content.decode())
        for model, model_admin in admin.site._registry.items():
            base = f"/admin/{model._meta.app_label}/{model._meta.model_name}/"
            self.assertEqual(self.admin.get(base).status_code, 200, base)
            response = self.admin.get(base + "add/")
            self.assertIn(response.status_code, (200, 403), base)
            obj = model.objects.first()
            if obj:
                self.assertEqual(self.admin.get(f"{base}{obj.pk}/change/").status_code, 200, base)

    def test_roles_limit_access(self):
        from django.contrib.auth.models import Group
        staff = self.make_user("r@example.com", User.Role.STAFF)
        staff.is_staff = True
        staff.save()
        staff.groups.add(Group.objects.get(name="Counsellor"))
        client = self.client_for(staff)
        self.assertEqual(client.get("/admin/enquiries/appointment/").status_code, 200)
        self.assertEqual(client.get("/admin/careers/application/").status_code, 403)
        self.assertEqual(client.get("/admin/accounts/user/").status_code, 403)
        self.assertEqual(client.get("/admin/").status_code, 200)

    def make_appointment(self, **extra):
        return Appointment.objects.create(name="=HYPERLINK()", email="k@example.com", message="m",
                                          service="resume", preferred_date=timezone.localdate(),
                                          preferred_time="10:00", **extra)

    def test_confirm_and_export(self):
        appointment = self.make_appointment()
        url = "/admin/enquiries/appointment/"
        self.admin.post(url, {"action": "confirm", "_selected_action": [appointment.pk]})
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, "confirmed")
        response = self.admin.post(url, {"action": "export_csv", "_selected_action": [appointment.pk]})
        self.assertIn("'=HYPERLINK()", response.content.decode())

    def test_erasure_needs_verification_and_confirmation(self):
        employer = self.make_employer("k@example.com")
        job = self.make_job(employer=employer)
        other = self.make_user("other@example.com")
        Application.objects.create(job=job, candidate=other, resume="resumes/x.pdf", resume_name="x",
                                   consent_at=timezone.now())
        self.make_appointment()
        request = DataRequest.objects.create(request_type="deletion", name="K", email="k@example.com")
        url = "/admin/enquiries/datarequest/"
        data = {"action": "erase", "_selected_action": [request.pk]}
        self.assertIn("cannot be undone", self.admin.post(url, data).content.decode())
        self.admin.post(url, {**data, "confirm_erase": "yes"})
        self.assertTrue(User.objects.filter(email="k@example.com").exists())  # not verified yet
        request.identity_verified = True
        request.save()
        self.admin.post(url, {**data, "confirm_erase": "yes"})
        self.assertFalse(User.objects.filter(email="k@example.com").exists())
        self.assertEqual(Appointment.objects.count(), 0)
        self.assertEqual(Application.objects.count(), 1)  # the other candidate keeps their record
        request.refresh_from_db()
        self.assertEqual(request.status, "completed")

    def test_retention_command(self):
        appointment = self.make_appointment(status="completed")
        Appointment.objects.filter(pk=appointment.pk).update(updated_at=timezone.now() - timedelta(days=900))
        call_command("purge_old_data", stdout=io.StringIO())
        self.assertEqual(Appointment.objects.count(), 1)
        call_command("purge_old_data", apply=True, stdout=io.StringIO())
        self.assertEqual(Appointment.objects.count(), 0)


class ContactDetailsTests(Base):
    def test_both_numbers_are_shown_and_callable(self):
        for path in ("/", "/contact/"):
            html = Client().get(path).content.decode()
            for shown, dialed in (("+91 87223 75898", "+918722375898"), ("+91 90351 91643", "+919035191643")):
                self.assertIn(f'href="tel:{dialed}"', html, path)
                self.assertIn(f">{shown}</a>", html, path)

    def test_contact_email_shown_on_contact_and_footer(self):
        for path in ("/", "/contact/"):
            html = Client().get(path).content.decode()
            self.assertIn('href="mailto:globalcareerbereau@gmail.com"', html, path)

    def test_instagram_link_in_footer(self):
        html = Client().get("/").content.decode()
        self.assertIn('href="https://www.instagram.com/global.career.bereau"', html)

    def test_whatsapp_group_link_on_contact_and_footer(self):
        link = "https://chat.whatsapp.com/FYB9rg6L4mb34NFLfg4Kj1"
        for path in ("/", "/contact/"):
            self.assertIn(f'href="{link}"', Client().get(path).content.decode(), path)

    def test_job_pages_send_people_to_the_whatsapp_group(self):
        job = JobListing.objects.public().first()
        html = Client().get(job.get_absolute_url()).content.decode()
        self.assertIn("Join our WhatsApp group to apply", html)
        self.assertIn("never in the group", html)

    def test_phone_numbers_split_on_commas(self):
        from core.models import SiteSettings

        site = SiteSettings(phone=" 8722375898 , ,9035191643 ")
        self.assertEqual(site.phone_numbers, ["8722375898", "9035191643"])
        self.assertEqual(SiteSettings(phone="").phone_numbers, [])


class ListingTests(JobTests):
    def test_advertised_listings_stay_pending_until_approved(self):
        call_command("add_listings", stdout=io.StringIO())
        call_command("add_listings", stdout=io.StringIO())
        self.assertEqual(JobListing.objects.filter(status="pending").count(), 6)
        self.assertNotIn("Junior Accountant", self.titles(q="junior accountant"))
        self.assertFalse(JobListing.objects.filter(status="published", title="Junior Accountant").exists())

    def test_categories_list_only_open_categories(self):
        categories = Client().get("/careers/").context["categories"]
        self.assertEqual(sum(total for _, _, total in categories), JobListing.objects.public().count())
        self.assertTrue(all(total > 0 for _, _, total in categories))

    def test_category_card_marks_current_and_filters(self):
        html = Client().get("/careers/", {"industry": "healthcare"}).content.decode()
        self.assertIn('aria-current="true"', html)
        self.assertEqual(self.titles(industry="healthcare"), {"Staff Nurse"})
