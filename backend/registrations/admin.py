"""Django Admin adapter: authentication, request handling and rendering only."""
from urllib.parse import urlencode

from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Count
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html
from rest_framework.exceptions import ValidationError

from .admin_input import organizer_input
from .dashboard import build_dashboard
from .domain import RuleViolation, require_complete_roster
from .exports import registrations_csv
from .models import Member, Team
from .queries import annotated_teams, available_individuals, filter_registrations, registration_stats
from .services.organizer import OrganizerPermissions, execute_command


class MemberInline(admin.TabularInline):
    model = Member
    extra = 0
    can_delete = False
    fields = ("is_leader", "full_name", "student_id", "major", "whatsapp", "academic_year", "paid_at", "paid_by")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


class TeamStatusForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ["status"]

    def clean_status(self):
        value = self.cleaned_data["status"]
        if value == Team.Status.APPROVED:
            try:
                require_complete_roster(self.instance.members.count())
            except RuleViolation as error:
                raise forms.ValidationError("Complete the four-person roster before approval.") from error
        return value


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    form = TeamStatusForm
    list_display = ("name", "status", "member_count", "payment_summary", "operations_link", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("name", "members__full_name", "members__student_id", "leader_email")
    readonly_fields = ("registration_code", "name", "leader_email", "consent_at", "created_at")
    fields = ("registration_code", "name", "leader_email", "status", "consent_at", "created_at")
    inlines = [MemberInline]
    actions = ["approve", "reject", "export_csv"]

    def has_add_permission(self, request):
        return False

    def get_queryset(self, request):
        return annotated_teams(super().get_queryset(request))

    @admin.display(description="Members", ordering="total_members")
    def member_count(self, obj):
        return obj.total_members

    @admin.action(description="Approve selected registrations", permissions=["change"])
    def approve(self, request, queryset):
        eligible = list(queryset.annotate(roster_count=Count("members", distinct=True)).filter(roster_count=4).values_list("pk", flat=True))
        Team.objects.filter(pk__in=eligible).update(status=Team.Status.APPROVED)
        self.message_user(request, f"Approved {len(eligible)} complete teams. Incomplete teams were skipped.")

    @admin.display(description="Fees confirmed")
    def payment_summary(self, obj):
        return f"{obj.paid_count}/{obj.total_members}"

    @admin.display(description="Operations")
    def operations_link(self, obj):
        return format_html('<a href="{}?team={}">Manage team</a>', reverse("admin:mindclash_operations"), obj.pk)

    def get_urls(self):
        return [
            path("operations/", self.admin_site.admin_view(self.operations), name="mindclash_operations"),
        ] + super().get_urls()

    def operations(self, request):
        if not (self.has_view_permission(request) and request.user.has_perm("registrations.view_member")):
            raise PermissionDenied
        can_team = self.has_change_permission(request)
        can_pay = request.user.has_perm("registrations.change_member")
        permissions = OrganizerPermissions(
            can_team=can_team,
            can_pay=can_pay,
            can_add=can_team and request.user.has_perm("registrations.add_member"),
            can_form=can_team and can_pay and request.user.has_perm("registrations.add_team"),
        )
        if request.method == "POST":
            team_id = request.POST.get("team")
            try:
                result = execute_command(organizer_input(request.POST, permissions), permissions, request.user.get_username())
                team_id = result.team_id
                messages.success(request, result.message)
            except IntegrityError:
                messages.error(request, "This student is already registered or the team name is already in use.")
            except (ValueError, TypeError, ValidationError) as error:
                messages.error(request, str(error))
            params = {"team": team_id} if team_id and str(team_id).isdigit() else {}
            return redirect(reverse("admin:mindclash_operations") + ("?" + urlencode(params) if params else ""))
        if request.method != "GET":
            return HttpResponseNotAllowed(["GET", "POST"])
        all_teams = self.get_queryset(request)
        stats = registration_stats(all_teams)
        teams, query, mode, selected = filter_registrations(all_teams, request.GET)
        if request.GET.get("export") == "csv":
            if not self.has_export_permission(request):
                raise PermissionDenied
            return self.export_csv(request, teams)
        page = Paginator(teams.order_by("-created_at", "-pk").prefetch_related("members"), 25).get_page(request.GET.get("page"))
        individuals = list(available_individuals(all_teams)) if permissions.can_assign else []
        context = {**self.admin_site.each_context(request), "title": "MINDCLASH Operations", "opts": self.model._meta,
                   "stats": stats, "page": page, "query": query, "mode": mode, "selected": selected or "",
                   "can_pay": permissions.can_pay, "can_team": permissions.can_team, "can_add": permissions.can_add, "can_assign": permissions.can_assign, "can_form": permissions.can_form, "individuals": individuals, "can_export": self.has_export_permission(request),
                   **build_dashboard(request, stats)}
        response = TemplateResponse(request, "admin/registrations/operations.html", context)
        response["Cache-Control"] = "no-store, private"
        return response

    @admin.action(description="Reject selected registrations", permissions=["change"])
    def reject(self, request, queryset):
        queryset.update(status=Team.Status.REJECTED)

    @admin.action(description="Export selected teams and members to CSV", permissions=["export"])
    def export_csv(self, request, queryset):
        return registrations_csv(queryset)

    def has_export_permission(self, request):
        return request.user.has_perm("registrations.view_team") and request.user.has_perm("registrations.view_member")
