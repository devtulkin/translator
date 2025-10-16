from __future__ import annotations

import datetime as dt
from collections.abc import Sequence

import factory
from django.utils import timezone

from . import models


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.User
        django_get_or_create = ("email",)

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    display_name = factory.Sequence(lambda n: f"User {n}")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    pronouns = factory.Faker("word")
    phone_number = factory.Faker("phone_number")
    date_of_birth = factory.LazyFunction(lambda: timezone.now().date() - dt.timedelta(days=25 * 365))
    city = factory.Faker("city")
    country = factory.Faker("country")
    bio = factory.Faker("paragraph")
    role = models.User.Role.PLAYER
    is_active = True

    @factory.post_generation
    def password(self, create: bool, extracted: str | Sequence[str] | None, **_: object) -> None:
        if isinstance(extracted, Sequence) and not isinstance(extracted, str):
            raw_password = extracted[0] if extracted else "password123"
        elif isinstance(extracted, str):
            raw_password = extracted
        else:
            raw_password = "password123"
        self.set_password(raw_password)
        if create:
            self.save()


class VenueFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.Venue

    name = factory.Sequence(lambda n: f"Venue {n}")
    slug = factory.Sequence(lambda n: f"venue-{n}")
    address_line = factory.Faker("street_address")
    city = factory.Faker("city")
    state = factory.Faker("state")
    country = factory.Faker("country")
    postal_code = factory.Faker("postcode")
    capacity = factory.Faker("random_int", min=50, max=500)
    indoor = factory.Faker("pybool")


class ClubFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.Club

    name = factory.Sequence(lambda n: f"Club {n}")
    slug = factory.Sequence(lambda n: f"club-{n}")
    description = factory.Faker("paragraph")
    founded_on = factory.LazyFunction(lambda: timezone.now().date() - dt.timedelta(days=10 * 365))
    city = factory.Faker("city")
    country = factory.Faker("country")
    primary_contact = factory.SubFactory(UserFactory)
    home_venue = factory.SubFactory(VenueFactory)


class TeamFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.Team

    name = factory.Sequence(lambda n: f"Team {n}")
    slug = factory.Sequence(lambda n: f"team-{n}")
    club = factory.SubFactory(ClubFactory)
    home_venue = factory.SubFactory(VenueFactory)
    captain = factory.SubFactory(UserFactory, role=models.User.Role.CAPTAIN)
    coach = factory.SubFactory(UserFactory)

    @factory.post_generation
    def members(self, create: bool, extracted: Sequence[models.User] | None, **_: object) -> None:
        if not create:
            return
        members = list(extracted or [])
        if self.captain and self.captain not in members:
            members.append(self.captain)
        for user in members:
            models.TeamMembership.objects.get_or_create(
                team=self,
                user=user,
                defaults={
                    "role": models.TeamMembership.Role.CAPTAIN if user == self.captain else models.TeamMembership.Role.PLAYER,
                    "is_captain": user == self.captain,
                },
            )


class TeamMembershipFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.TeamMembership

    team = factory.SubFactory(TeamFactory)
    user = factory.SubFactory(UserFactory)
    role = models.TeamMembership.Role.PLAYER
    is_captain = False
    is_active = True
    joined_at = factory.LazyFunction(lambda: timezone.now().date() - dt.timedelta(days=30))


class TournamentFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.Tournament

    name = factory.Sequence(lambda n: f"Tournament {n}")
    slug = factory.Sequence(lambda n: f"tournament-{n}")
    organizer = factory.SubFactory(UserFactory, role=models.User.Role.ORGANIZER)
    club = factory.SubFactory(ClubFactory)
    venue = factory.SubFactory(VenueFactory)
    start_date = factory.LazyFunction(lambda: timezone.now().date() + dt.timedelta(days=30))
    end_date = factory.LazyAttribute(lambda obj: obj.start_date + dt.timedelta(days=2))
    application_deadline = factory.LazyAttribute(lambda obj: obj.start_date - dt.timedelta(days=10))
    capacity = 16
    description = factory.Faker("paragraph")
    status = models.Tournament.Status.PLANNED
    is_public = True


class TournamentApplicationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.TournamentApplication

    tournament = factory.SubFactory(TournamentFactory)
    team = factory.SubFactory(TeamFactory)
    submitted_by = factory.SubFactory(UserFactory)
    status = models.TournamentApplication.Status.PENDING

    @factory.post_generation
    def ensure_review(self, create: bool, extracted: object, **_: object) -> None:
        if not create:
            return
        if self.status in {self.Status.APPROVED, self.Status.REJECTED}:
            if self.reviewed_by is None:
                self.reviewed_by = self.tournament.organizer
            if self.reviewed_at is None:
                self.reviewed_at = timezone.now()
            self.save()


class TournamentResultFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.TournamentResult

    tournament = factory.SubFactory(TournamentFactory)
    team = factory.SubFactory(TeamFactory)
    placement = 1
    points = 10

    @factory.post_generation
    def ensure_application(self, create: bool, extracted: object, **_: object) -> None:
        if not create:
            return
        application, _ = models.TournamentApplication.objects.get_or_create(
            tournament=self.tournament,
            team=self.team,
            defaults={
                "submitted_by": self.team.captain or self.tournament.organizer,
                "status": models.TournamentApplication.Status.APPROVED,
                "reviewed_by": self.tournament.organizer,
                "reviewed_at": timezone.now(),
            },
        )
        if application.status != models.TournamentApplication.Status.APPROVED:
            application.status = models.TournamentApplication.Status.APPROVED
            application.reviewed_by = application.reviewed_by or self.tournament.organizer
            application.reviewed_at = application.reviewed_at or timezone.now()
            application.save()
