from __future__ import annotations

from django.conf import settings
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    """Custom manager for the bespoke user model."""

    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra_fields: object) -> "User":
        if not email:
            raise ValueError("The email address must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields: object) -> "User":
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str | None = None, **extra_fields: object) -> "User":
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.Role.ADMIN)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Primary authentication model with role and visibility support."""

    class Role(models.TextChoices):
        PLAYER = "player", _("Player")
        CAPTAIN = "captain", _("Captain")
        ORGANIZER = "organizer", _("Organizer")
        ADMIN = "admin", _("Admin")

    email = models.EmailField(unique=True)
    display_name = models.CharField(max_length=150)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    pronouns = models.CharField(max_length=50, blank=True)
    phone_number = models.CharField(max_length=32, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    city = models.CharField(max_length=128, blank=True)
    country = models.CharField(max_length=128, blank=True)
    bio = models.TextField(blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PLAYER)

    is_email_public = models.BooleanField(default=False)
    is_phone_public = models.BooleanField(default=False)
    is_pronouns_public = models.BooleanField(default=False)
    is_location_public = models.BooleanField(default=False)

    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["display_name"]

    class Meta:
        verbose_name = "user"
        verbose_name_plural = "users"
        ordering = ("display_name", "email")

    def __str__(self) -> str:
        return self.display_name or self.email

    def get_full_name(self) -> str:
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name or self.display_name

    def get_short_name(self) -> str:
        return self.display_name


class Club(models.Model):
    """Represents an umbrella organisation for teams."""

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    founded_on = models.DateField(null=True, blank=True)
    city = models.CharField(max_length=128)
    country = models.CharField(max_length=128)
    primary_contact = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="primary_clubs",
        null=True,
        blank=True,
    )
    home_venue = models.ForeignKey(
        "Venue",
        on_delete=models.SET_NULL,
        related_name="resident_clubs",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)
        constraints = [
            models.UniqueConstraint(fields=["name", "city", "country"], name="unique_club_per_location"),
        ]

    def __str__(self) -> str:
        return self.name


class Venue(models.Model):
    """Physical location where teams train or tournaments occur."""

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    address_line = models.CharField(max_length=255)
    city = models.CharField(max_length=128)
    state = models.CharField(max_length=128, blank=True)
    country = models.CharField(max_length=128)
    postal_code = models.CharField(max_length=32, blank=True)
    capacity = models.PositiveIntegerField(null=True, blank=True)
    indoor = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)
        constraints = [
            models.UniqueConstraint(fields=["name", "city", "country"], name="unique_venue_per_location"),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.city})"


class Team(models.Model):
    """Competitive roster participating in tournaments."""

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name="teams",
        null=True,
        blank=True,
    )
    home_venue = models.ForeignKey(
        Venue,
        on_delete=models.SET_NULL,
        related_name="home_teams",
        null=True,
        blank=True,
    )
    captain = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="captained_teams",
        null=True,
        blank=True,
    )
    coach = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="coached_teams",
        null=True,
        blank=True,
    )
    founded_on = models.DateField(null=True, blank=True)
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="TeamMembership",
        related_name="teams",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)
        constraints = [
            models.UniqueConstraint(fields=["name", "club"], name="unique_team_per_club"),
        ]

    def __str__(self) -> str:
        if self.club:
            return f"{self.name} ({self.club.name})"
        return self.name

    def clean(self) -> None:
        super().clean()
        if self.pk and self.captain_id:
            has_membership = self.memberships.filter(user_id=self.captain_id, is_active=True).exists()
            if not has_membership:
                raise ValidationError({"captain": "Captain must be an active team member."})


class TeamMembership(models.Model):
    """Associates a user with a team and captures their role."""

    class Role(models.TextChoices):
        PLAYER = "player", _("Player")
        COACH = "coach", _("Coach")
        MANAGER = "manager", _("Manager")
        CAPTAIN = "captain", _("Captain")

    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="team_memberships")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PLAYER)
    is_captain = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    joined_at = models.DateField(default=timezone.now)
    left_at = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("team", "user")
        unique_together = ("team", "user")
        constraints = [
            models.CheckConstraint(
                check=Q(left_at__isnull=True) | Q(left_at__gte=F("joined_at")),
                name="membership_left_after_joined",
            ),
            models.CheckConstraint(
                check=Q(is_captain=False) | Q(role=Role.CAPTAIN),
                name="captain_role_consistency",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user.display_name} @ {self.team.name}"

    def clean(self) -> None:
        super().clean()
        if self.is_captain and self.role != self.Role.CAPTAIN:
            raise ValidationError({"role": "Captain memberships must use the captain role."})
        if self.left_at and self.left_at < self.joined_at:
            raise ValidationError({"left_at": "Departure cannot precede join date."})


class Tournament(models.Model):
    """Organised event where teams compete."""

    class Status(models.TextChoices):
        PLANNED = "planned", _("Planned")
        ACTIVE = "active", _("Active")
        COMPLETED = "completed", _("Completed")
        CANCELLED = "cancelled", _("Cancelled")

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="organised_tournaments",
    )
    club = models.ForeignKey(
        Club,
        on_delete=models.SET_NULL,
        related_name="tournaments",
        null=True,
        blank=True,
    )
    venue = models.ForeignKey(
        Venue,
        on_delete=models.SET_NULL,
        related_name="tournaments",
        null=True,
        blank=True,
    )
    start_date = models.DateField()
    end_date = models.DateField()
    application_deadline = models.DateField(null=True, blank=True)
    capacity = models.PositiveIntegerField()
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    applicants = models.ManyToManyField(
        "Team",
        through="TournamentApplication",
        related_name="tournaments",
    )

    class Meta:
        ordering = ("start_date", "name")
        constraints = [
            models.CheckConstraint(
                check=Q(end_date__gte=F("start_date")),
                name="tournament_ends_after_it_starts",
            ),
            models.CheckConstraint(
                check=Q(application_deadline__isnull=True) | Q(application_deadline__lte=F("start_date")),
                name="application_deadline_before_start",
            ),
        ]

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        super().clean()
        if self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date must be on or after the start date."})
        if self.application_deadline and self.application_deadline > self.start_date:
            raise ValidationError({"application_deadline": "Application deadline must be on or before the start date."})


class TournamentApplication(models.Model):
    """Represents a team's intent to participate in a tournament."""

    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        APPROVED = "approved", _("Approved")
        REJECTED = "rejected", _("Rejected")
        WITHDRAWN = "withdrawn", _("Withdrawn")

    tournament = models.ForeignKey(
        Tournament,
        on_delete=models.CASCADE,
        related_name="applications",
    )
    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="tournament_applications",
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="submitted_applications",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="reviewed_applications",
        null=True,
        blank=True,
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ("tournament", "team")
        unique_together = ("tournament", "team")
        constraints = [
            models.CheckConstraint(
                check=
                Q(status=Status.PENDING)
                | Q(status=Status.WITHDRAWN)
                | (Q(reviewed_by__isnull=False) & Q(reviewed_at__isnull=False)),
                name="review_fields_required_when_processed",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.team.name} -> {self.tournament.name} ({self.get_status_display()})"

    def clean(self) -> None:
        super().clean()
        if self.status in {self.Status.APPROVED, self.Status.REJECTED}:
            errors: dict[str, str] = {}
            if self.reviewed_by is None:
                errors["reviewed_by"] = "Processed applications must record a reviewer."
            if self.reviewed_at is None:
                errors["reviewed_at"] = "Processed applications must record a review timestamp."
            if errors:
                raise ValidationError(errors)


class TournamentResult(models.Model):
    """Stores the final placement of a team within a tournament."""

    tournament = models.ForeignKey(
        Tournament,
        on_delete=models.CASCADE,
        related_name="results",
    )
    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="results",
    )
    placement = models.PositiveIntegerField()
    points = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("tournament", "placement")
        unique_together = ("tournament", "team")
        constraints = [
            models.UniqueConstraint(fields=("tournament", "placement"), name="unique_tournament_placement"),
            models.CheckConstraint(check=Q(placement__gte=1), name="placement_positive"),
        ]

    def __str__(self) -> str:
        return f"{self.tournament.name}: {self.team.name} #{self.placement}"

    def clean(self) -> None:
        super().clean()
        try:
            application = self.tournament.applications.get(team=self.team)
        except TournamentApplication.DoesNotExist as exc:  # type: ignore[attr-defined]
            raise ValidationError({"team": "Result cannot be recorded for a team without an application."}) from exc
        if application.status != TournamentApplication.Status.APPROVED:
            raise ValidationError({"team": "Only approved teams can have results recorded."})
