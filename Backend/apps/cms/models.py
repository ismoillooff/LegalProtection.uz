from django.core.validators import RegexValidator
from django.db import models


class SiteSettings(models.Model):
    site_name = models.CharField(max_length=120, default="Advokatura")
    tagline = models.CharField(max_length=180, default="Universal Legal Protection")
    phone = models.CharField(max_length=40, default="+998 71 200 00 00")
    email = models.EmailField(default="info@advokatura.uz")
    address = models.CharField(max_length=255, default="Toshkent, Amir Temur ko'chasi 12")
    working_hours = models.CharField(max_length=180, default="Du-Ju 9:00 — 18:00")
    telegram_bot = models.CharField(max_length=100, default="@advokatura_bot")
    telegram_url = models.URLField(blank=True, default="")
    instagram_url = models.URLField(blank=True, default="")
    youtube_url = models.URLField(blank=True, default="https://youtube.com")
    telegram_channel_id = models.CharField(
        max_length=64,
        blank=True,
        default="",
        validators=[
            RegexValidator(
                regex=r"^-?\d+$",
                message="Telegram kanal ID faqat raqamlardan iborat bo‘lishi kerak.",
            )
        ],
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Sayt sozlamasi"
        verbose_name_plural = "Sayt sozlamalari"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self) -> str:
        return self.site_name


class SiteText(models.Model):
    """A frontend-owned text key with a CMS override value.

    Keys deliberately support dotted paths (for example
    ``home.hero.heading``).  The frontend publishes the catalogue and default
    values, while this table only stores overrides created by an administrator.
    """

    key = models.CharField(
        max_length=190,
        unique=True,
        db_index=True,
        validators=[
            RegexValidator(
                regex=r"^[A-Za-z0-9][A-Za-z0-9._-]*$",
                message="Kalit harf yoki raqam bilan boshlanishi va faqat harf, raqam, nuqta, _ yoki - dan iborat bo‘lishi kerak.",
            )
        ],
    )
    value = models.TextField(blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("key",)
        verbose_name = "Sayt matni"
        verbose_name_plural = "Sayt matnlari"

    def __str__(self) -> str:
        return self.key


class OrderedContent(models.Model):
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SocialLink(OrderedContent):
    class Platform(models.TextChoices):
        TELEGRAM = "telegram", "Telegram"
        INSTAGRAM = "instagram", "Instagram"
        YOUTUBE = "youtube", "YouTube"
        FACEBOOK = "facebook", "Facebook"

    platform = models.CharField(max_length=20, choices=Platform.choices)
    url = models.URLField()

    class Meta:
        ordering = ("sort_order", "pk")
        verbose_name = "Ijtimoiy tarmoq havolasi"
        verbose_name_plural = "Ijtimoiy tarmoq havolalari"

    def __str__(self) -> str:
        return f"{self.get_platform_display()} — {self.url}"


class CaseStudy(OrderedContent):
    title = models.CharField(max_length=220)
    category = models.CharField(max_length=100)
    problem = models.TextField()
    solution = models.TextField()
    result = models.TextField()
    case_date = models.DateField()
    duration = models.CharField(max_length=60)

    class Meta:
        ordering = ("sort_order", "-case_date", "pk")
        verbose_name = "Ish"
        verbose_name_plural = "Ishlar"

    def __str__(self) -> str:
        return self.title


class Service(OrderedContent):
    slug = models.SlugField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, default="Scale")
    name = models.CharField(max_length=160)
    short = models.TextField()
    details = models.JSONField(default=list)

    class Meta:
        ordering = ("sort_order", "pk")
        verbose_name = "Xizmat"
        verbose_name_plural = "Xizmatlar"

    def __str__(self) -> str:
        return self.name


class PricingPlan(OrderedContent):
    name = models.CharField(max_length=160)
    price = models.CharField(max_length=100)
    suffix = models.CharField(max_length=100, blank=True, default="")
    description = models.TextField()
    features = models.JSONField(default=list)
    highlight = models.BooleanField(default=False)

    class Meta:
        ordering = ("sort_order", "pk")
        verbose_name = "Tarif"
        verbose_name_plural = "Tariflar"

    def __str__(self) -> str:
        return self.name


class ConsultationType(OrderedContent):
    title = models.CharField(max_length=160)
    description = models.TextField()
    price = models.CharField(max_length=100)

    class Meta:
        ordering = ("sort_order", "pk")
        verbose_name = "Konsultatsiya formati"
        verbose_name_plural = "Konsultatsiya formatlari"

    def __str__(self) -> str:
        return self.title


class Video(OrderedContent):
    youtube_id = models.CharField(max_length=32, unique=True)
    title = models.CharField(max_length=220)
    category = models.CharField(max_length=100)
    duration = models.CharField(max_length=30, blank=True, default="")
    description = models.TextField(blank=True, default="")
    featured = models.BooleanField(default=False)

    class Meta:
        ordering = ("sort_order", "pk")
        verbose_name = "Video"
        verbose_name_plural = "Videolar"
        constraints = [
            models.UniqueConstraint(
                fields=("featured",),
                condition=models.Q(featured=True),
                name="cms_single_featured_video",
            )
        ]

    def __str__(self) -> str:
        return self.title


class WebsiteLead(models.Model):
    class Kind(models.TextChoices):
        CONTACT = "contact", "Murojaat"
        BOOKING = "booking", "Konsultatsiya broni"

    kind = models.CharField(max_length=20, choices=Kind.choices)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True, default="")
    topic = models.CharField(max_length=150, blank=True, default="")
    message = models.TextField(blank=True, default="")
    service = models.CharField(max_length=150, blank=True, default="")
    preferred_date = models.DateField(null=True, blank=True)
    preferred_time = models.CharField(max_length=20, blank=True, default="")
    telegram_delivered = models.BooleanField(default=False)
    telegram_error = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Sayt leadi"
        verbose_name_plural = "Sayt leadlari"

    def __str__(self) -> str:
        return f"{self.name} — {self.get_kind_display()}"
