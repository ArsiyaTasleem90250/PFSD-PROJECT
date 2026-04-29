from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class CustomUser(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = "admin", "Admin"
        CITIZEN = "citizen", "Citizen"
        OBSERVER = "observer", "Election Observer"
        VOTER = "voter", "Voter (Legacy)"

    role = models.CharField(
        max_length=12,
        choices=Roles.choices,
        default=Roles.CITIZEN,
    )
    is_active_now = models.BooleanField(default=False)

    @property
    def normalized_role(self):
        if self.role == self.Roles.VOTER:
            return self.Roles.CITIZEN
        return self.role

    @property
    def role_label(self):
        if self.normalized_role == self.Roles.CITIZEN:
            return "Citizen"
        return self.Roles(self.normalized_role).label

    def __str__(self):
        return self.username


class RoleProfileBase(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    username = models.CharField(max_length=150)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def __str__(self):
        return self.username


class AdminProfile(RoleProfileBase):
    class Meta:
        db_table = "admin"
        verbose_name = "Admin"
        verbose_name_plural = "Admins"


class CitizenProfile(RoleProfileBase):
    class Meta:
        db_table = "citizen"
        verbose_name = "Citizen"
        verbose_name_plural = "Citizens"


class ElectionObserverProfile(RoleProfileBase):
    class Meta:
        db_table = "election_observer"
        verbose_name = "Election Observer"
        verbose_name_plural = "Election Observers"


def role_profile_defaults(user):
    return {
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
    }


ROLE_PROFILE_MODELS = {
    CustomUser.Roles.ADMIN: AdminProfile,
    CustomUser.Roles.CITIZEN: CitizenProfile,
    CustomUser.Roles.OBSERVER: ElectionObserverProfile,
}


@receiver(post_save, sender=CustomUser)
def sync_role_profile(sender, instance, **kwargs):
    active_model = ROLE_PROFILE_MODELS.get(instance.normalized_role, CitizenProfile)
    defaults = role_profile_defaults(instance)

    for model in ROLE_PROFILE_MODELS.values():
        if model == active_model:
            model.objects.update_or_create(user=instance, defaults=defaults)
        else:
            model.objects.filter(user=instance).delete()


class Election(models.Model):
    class Status(models.TextChoices):
        UPCOMING = "upcoming", "Upcoming"
        LIVE = "live", "Live"
        COMPLETED = "completed", "Completed"

    title = models.CharField(max_length=180)
    constituency = models.CharField(max_length=160)
    polling_date = models.DateField()
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.UPCOMING,
    )
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("polling_date", "title")

    def __str__(self):
        return f"{self.title} - {self.constituency}"


class ElectionUpdate(models.Model):
    election = models.ForeignKey(
        Election,
        on_delete=models.CASCADE,
        related_name="updates",
    )
    title = models.CharField(max_length=180)
    content = models.TextField()
    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="posted_updates",
    )
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-published_at",)

    def __str__(self):
        return self.title


class IssueReport(models.Model):
    class Category(models.TextChoices):
        DELAY = "delay", "Polling Delay"
        ACCESSIBILITY = "accessibility", "Accessibility Issue"
        MISINFORMATION = "misinformation", "Misinformation"
        SAFETY = "safety", "Safety Concern"
        VIOLATION = "violation", "Code of Conduct Violation"
        TECHNICAL = "technical", "Technical Disruption"

    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        UNDER_REVIEW = "under_review", "Under Review"
        ESCALATED = "escalated", "Escalated"
        RESOLVED = "resolved", "Resolved"

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    election = models.ForeignKey(
        Election,
        on_delete=models.CASCADE,
        related_name="issue_reports",
    )
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="issue_reports",
    )
    category = models.CharField(max_length=20, choices=Category.choices)
    location = models.CharField(max_length=180)
    description = models.TextField()
    priority = models.CharField(
        max_length=12,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SUBMITTED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.election.title} - {self.get_category_display()}"


class ObserverNote(models.Model):
    class Severity(models.TextChoices):
        INFO = "info", "Informational"
        CAUTION = "caution", "Needs Attention"
        MAJOR = "major", "Major Concern"

    election = models.ForeignKey(
        Election,
        on_delete=models.CASCADE,
        related_name="observer_notes",
    )
    observer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="observer_notes",
    )
    polling_station = models.CharField(max_length=180)
    summary = models.CharField(max_length=180)
    details = models.TextField()
    severity = models.CharField(
        max_length=12,
        choices=Severity.choices,
        default=Severity.INFO,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.election.title} - {self.summary}"


class Candidate(models.Model):
    name = models.CharField(max_length=100)
    party = models.CharField(max_length=100)
    manifesto = models.TextField()
    photo = models.ImageField(upload_to="candidates/", blank=True, null=True)

    def __str__(self):
        return self.name


class Voter(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    has_voted = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username


class Vote(models.Model):
    voter = models.OneToOneField(Voter, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    voted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.voter.user.username} voted for {self.candidate.name}"
