from __future__ import annotations

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from . import models


class TeamMembershipInline(admin.TabularInline):
    model = models.TeamMembership
    extra = 0
    autocomplete_fields = ("user",)


@admin.register(models.User)
class UserAdmin(BaseUserAdmin):
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            _("Personal info"),
            {
                "fields": (
                    "display_name",
                    "first_name",
                    "last_name",
                    "pronouns",
                    "bio",
                    "phone_number",
                    "date_of_birth",
                    "city",
                    "country",
                )
            },
        ),
        (
            _("Visibility"),
            {
                "fields": (
                    "role",
                    "is_email_public",
                    "is_phone_public",
                    "is_pronouns_public",
                    "is_location_public",
                )
            },
        ),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "display_name",
                    "role",
                    "password1",
                    "password2",
                    "is_staff",
                    "is_superuser",
                ),
            },
        ),
    )
    list_display = ("email", "display_name", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("email", "display_name", "first_name", "last_name")
    ordering = ("email",)
    filter_horizontal = ("groups", "user_permissions")


@admin.register(models.Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "country", "primary_contact")
    list_filter = ("country",)
    search_fields = ("name", "city", "country")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("primary_contact", "home_venue")


@admin.register(models.Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "country", "capacity", "indoor")
    list_filter = ("country", "indoor")
    search_fields = ("name", "city", "country")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(models.Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "club", "captain", "coach")
    list_filter = ("club",)
    search_fields = ("name", "slug", "club__name")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("club", "home_venue", "captain", "coach")
    inlines = (TeamMembershipInline,)


@admin.register(models.TeamMembership)
class TeamMembershipAdmin(admin.ModelAdmin):
    list_display = ("team", "user", "role", "is_captain", "is_active")
    list_filter = ("role", "is_active", "is_captain")
    search_fields = ("team__name", "user__display_name", "user__email")
    autocomplete_fields = ("team", "user")


@admin.register(models.Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ("name", "start_date", "end_date", "status", "organizer")
    list_filter = ("status", "start_date")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("organizer", "club", "venue")


@admin.register(models.TournamentApplication)
class TournamentApplicationAdmin(admin.ModelAdmin):
    list_display = ("tournament", "team", "status", "submitted_at")
    list_filter = ("status", "tournament")
    search_fields = ("tournament__name", "team__name")
    autocomplete_fields = ("tournament", "team", "submitted_by", "reviewed_by")


@admin.register(models.TournamentResult)
class TournamentResultAdmin(admin.ModelAdmin):
    list_display = ("tournament", "team", "placement", "points")
    list_filter = ("tournament",)
    search_fields = ("tournament__name", "team__name")
    autocomplete_fields = ("tournament", "team")
