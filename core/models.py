from django.db import models

from .images import optimise_image

PHOTO_BASE = "https://images.unsplash.com/"


class SiteSettings(models.Model):
    """One row holding company facts. Blank fields are hidden on the site instead of being invented."""

    legal_name = models.CharField("registered legal name", max_length=200, blank=True)
    company_registration = models.CharField("company registration number", max_length=100, blank=True)
    contact_email = models.EmailField(blank=True)
    phone = models.CharField(max_length=80, blank=True, help_text="Separate several numbers with commas.")
    address = models.TextField(blank=True)
    office_hours = models.CharField(max_length=120, blank=True)
    linkedin_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    whatsapp_url = models.URLField("WhatsApp group invite link", blank=True)

    hero_heading = models.CharField(max_length=120, default="Find your next job with Global Career Bureau.")
    hero_statement = models.TextField(
        default="Browse openings in India and overseas, join our WhatsApp group, and get support with your "
        "resume and documents. We never guarantee jobs, salaries or visas."
    )
    intro_heading = models.CharField(max_length=120, default="Your Future. Our Direction.")
    intro_text = models.TextField(
        default="Global Career Bureau brings together career opportunities, education guidance, professional "
        "counselling and recruitment solutions under one organisation. We help individuals make informed "
        "decisions and help organisations discover the right talent."
    )

    fees_statement = models.TextField(
        default="Our fee schedule has not been published yet. Ask for a written quotation, including what is "
        "and is not covered, before you pay for any service."
    )
    refund_statement = models.TextField(
        default="Our refund terms have not been published yet. Ask for them in writing before you pay."
    )
    mea_rc_number = models.CharField(
        "MEA Recruiting Agent registration (RC) number", max_length=120, blank=True,
        help_text="Required by the Emigration Act, 1983 to recruit for jobs outside India. While blank, "
        "job listings located outside India cannot be published.",
    )
    grievance_officer_name = models.CharField(max_length=120, blank=True)
    grievance_officer_email = models.EmailField(blank=True)
    legal_pages_reviewed = models.BooleanField(
        default=False, help_text="Tick only after a lawyer has reviewed the policy pages. Removes the draft banner."
    )

    class Meta:
        verbose_name = verbose_name_plural = "site settings"

    def __str__(self):
        return "Site settings"

    @property
    def phone_numbers(self):
        return [number.strip() for number in self.phone.split(",") if number.strip()]

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        return cls.objects.filter(pk=1).first() or cls()


class SiteImage(models.Model):
    """Staff can replace any photograph. Defaults are Unsplash-licensed photographs."""

    DEFAULTS = {
        "hero": ("photo-1486406146926-c627a92ad1ab", "Glass office towers seen from street level"),
        "intro": ("photo-1523240795612-9a054b0db644", "Students working together in a library"),
        "education": ("photo-1541339907198-e08756dedf3f", "Graduates throwing their caps in front of a city skyline"),
        "counselling": ("photo-1573496359142-b8d87734a5a2", "A professional seated by an office window with a laptop"),
        "employers": ("photo-1431540015161-0bf868a2d407", "A boardroom with a long table and full-height windows"),
        "development": ("photo-1552664730-d307ca884978", "A team in a training workshop"),
    }

    slot = models.CharField(max_length=20, unique=True, choices=[(k, k.title()) for k in DEFAULTS])
    image = models.ImageField(upload_to="site/")
    alt_text = models.CharField(max_length=200)

    def __str__(self):
        return self.get_slot_display()

    def save(self, *args, **kwargs):
        optimise_image(self.image)
        super().save(*args, **kwargs)

    @classmethod
    def resolve(cls):
        """Return {slot: {src, srcset, alt}} for templates."""
        uploaded = {i.slot: i for i in cls.objects.all()}
        photos = {}
        for slot, (photo_id, alt) in cls.DEFAULTS.items():
            if slot in uploaded:
                photos[slot] = {"src": uploaded[slot].image.url, "srcset": "", "alt": uploaded[slot].alt_text}
                continue
            base = f"{PHOTO_BASE}{photo_id}?auto=format&fit=crop&q=70"
            photos[slot] = {
                "src": f"{base}&w=1600",
                "srcset": ", ".join(f"{base}&w={w} {w}w" for w in (640, 1000, 1600, 2200)),
                "alt": alt,
            }
        return photos
