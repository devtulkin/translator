from __future__ import annotations

import datetime as dt

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from core import factories
from core import models


class UserModelTests(TestCase):
    def test_role_display_provides_human_readable_value(self) -> None:
        user = factories.UserFactory(role=models.User.Role.CAPTAIN)
        self.assertEqual(user.get_role_display(), "Captain")


class TeamModelTests(TestCase):
    def test_captain_must_be_member(self) -> None:
        captain = factories.UserFactory(role=models.User.Role.CAPTAIN)
        club = factories.ClubFactory()
        team = models.Team.objects.create(
            name="Test Team",
            slug="test-team",
            club=club,
            captain=captain,
        )

        with self.assertRaises(ValidationError):
            team.full_clean()

        models.TeamMembership.objects.create(
            team=team,
            user=captain,
            role=models.TeamMembership.Role.CAPTAIN,
            is_captain=True,
        )

        # Should no longer raise after captain is registered as a member
        team.full_clean()

    def test_membership_left_at_must_follow_joined_at(self) -> None:
        membership = factories.TeamMembershipFactory()
        membership.left_at = membership.joined_at - dt.timedelta(days=1)

        with self.assertRaises(ValidationError):
            membership.full_clean()


class TournamentModelTests(TestCase):
    def test_end_date_cannot_precede_start_date(self) -> None:
        organizer = factories.UserFactory(role=models.User.Role.ORGANIZER)
        tournament = models.Tournament(
            name="Winter Cup",
            slug="winter-cup",
            organizer=organizer,
            start_date=dt.date(2025, 1, 5),
            end_date=dt.date(2024, 12, 30),
            capacity=8,
        )

        with self.assertRaises(ValidationError):
            tournament.full_clean()

    def test_application_deadline_must_precede_start(self) -> None:
        tournament = factories.TournamentFactory()
        tournament.application_deadline = tournament.start_date + dt.timedelta(days=1)

        with self.assertRaises(ValidationError):
            tournament.full_clean()

    def test_application_requires_review_metadata_when_processed(self) -> None:
        application = factories.TournamentApplicationFactory(
            status=models.TournamentApplication.Status.APPROVED,
        )
        application.reviewed_by = None
        application.reviewed_at = None

        with self.assertRaises(ValidationError):
            application.full_clean()

        application.reviewed_by = application.tournament.organizer
        application.reviewed_at = timezone.now()
        application.full_clean()

    def test_result_requires_approved_application(self) -> None:
        tournament = factories.TournamentFactory()
        team = factories.TeamFactory()
        application = models.TournamentApplication.objects.create(
            tournament=tournament,
            team=team,
            submitted_by=factories.UserFactory(),
        )

        result = models.TournamentResult(
            tournament=tournament,
            team=team,
            placement=1,
            points=5,
        )

        with self.assertRaises(ValidationError):
            result.full_clean()

        application.status = models.TournamentApplication.Status.APPROVED
        application.reviewed_by = tournament.organizer
        application.reviewed_at = timezone.now()
        application.save()

        result.full_clean()
