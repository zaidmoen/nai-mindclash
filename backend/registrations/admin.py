"""Django Admin adapter: authentication, request handling and rendering only."""
from urllib.parse import urlencode

from django import forms
from django.contrib import admin, messages
from django.contrib.admin.utils import unquote
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html
import json
from rest_framework.exceptions import ValidationError

from .admin_input import organizer_input
from .admin_identity import operator_from_request, require_operator
from .dashboard import build_dashboard
from .domain import RuleViolation, require_complete_roster
from .exports import registrations_csv
from .models import AuditEvent, Member, Team
from .queries import annotated_teams, available_individuals, filter_registrations, registration_stats
from .services.organizer import OrganizerPermissions, execute_command
from .services.admin_mutations import change_team_statuses, delete_registrations
from .services.audit import record_export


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

    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        if request.method == "POST" and object_id is not None:
            if not self.has_change_permission(request):
                raise PermissionDenied
            prompt = require_operator(request, self.admin_site)
            if prompt is not None:
                return prompt
        # Lock before validation to avoid overwriting a concurrent assignment/status change.
        if request.method == "POST" and object_id is not None:
            value = unquote(object_id)
            if value.isascii() and value.isdigit() and len(value) <= 19 and int(value) <= 2**63 - 1:
                with transaction.atomic():
                    list(Team.objects.select_for_update().filter(pk=int(value)))
                    return super().changeform_view(request, object_id, form_url, extra_context)
        return super().changeform_view(request, object_id, form_url, extra_context)

    def changelist_view(self, request, extra_context=None):
        if request.method == "POST":
            # Django renders an action selector at the top and optionally at the
            # bottom. Follow the submitted index rather than the last value.
            actions = request.POST.getlist("action")
            try:
                index = int(request.POST.get("index", "0"))
                action = actions[index] if 0 <= index < len(actions) else ""
            except (ValueError, TypeError):
                action = ""
            # The stock bulk-delete action asks for confirmation before mutation.
            if action != "delete_selected" or request.POST.get("post") == "yes":
                prompt = require_operator(request, self.admin_site)
                if prompt is not None:
                    return prompt
        return super().changelist_view(request, extra_context)

    def delete_view(self, request, object_id, extra_context=None):
        if request.method == "POST":
            if not self.has_delete_permission(request):
                raise PermissionDenied
            prompt = require_operator(request, self.admin_site)
            if prompt is not None:
                return prompt
        return super().delete_view(request, object_id, extra_context)

    def save_model(self, request, obj, form, change):
        if not change:
            raise PermissionDenied
        # Only status is editable; do not overwrite stale fields on the model.
        if "status" in form.changed_data:
            change_team_statuses([obj.pk], obj.status, actor=request.user.get_username(), operator_name=operator_from_request(request), actor_id=request.user.pk)

    def delete_model(self, request, obj):
        delete_registrations([obj.pk], actor=request.user.get_username(), operator_name=operator_from_request(request), actor_id=request.user.pk)

    def delete_queryset(self, request, queryset):
        delete_registrations(list(queryset.values_list("pk", flat=True)),
                             actor=request.user.get_username(), operator_name=operator_from_request(request), actor_id=request.user.pk)

    @admin.display(description="Members", ordering="total_members")
    def member_count(self, obj):
        return obj.total_members

    @admin.action(description="Approve selected registrations", permissions=["change"])
    def approve(self, request, queryset):
        count = change_team_statuses(list(queryset.values_list("pk", flat=True)), Team.Status.APPROVED,
                                     actor=request.user.get_username(), operator_name=operator_from_request(request), actor_id=request.user.pk, skip_incomplete=True)
        self.message_user(request, f"Approved {count} complete teams. Incomplete teams were skipped.")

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
            if request.POST.get("action") == "export_csv":
                if not self.has_export_permission(request):
                    raise PermissionDenied
                prompt = require_operator(request, self.admin_site)
                if prompt is not None:
                    return prompt
                teams, _, _, _ = filter_registrations(self.get_queryset(request), request.GET)
                response = registrations_csv(teams)
                record_export(teams, actor=request.user.get_username(),
                              operator_name=operator_from_request(request), actor_id=request.user.pk, channel="operations")
                return response
            prompt = require_operator(request, self.admin_site)
            if prompt is not None:
                return prompt
            team_id = request.POST.get("team")
            try:
                result = execute_command(organizer_input(request.POST, permissions), permissions, request.user.get_username(), operator_name=operator_from_request(request), actor_id=request.user.pk)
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
            # Downloads require a named, CSRF-protected POST; old links cannot bypass it.
            if not self.has_export_permission(request):
                raise PermissionDenied
            messages.info(request, "استخدم زر تصدير CSV وأدخل اسمك قبل التنزيل.")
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
        change_team_statuses(list(queryset.values_list("pk", flat=True)), Team.Status.REJECTED,
                             actor=request.user.get_username(), operator_name=operator_from_request(request), actor_id=request.user.pk)

    @admin.action(description="Export selected teams and members to CSV", permissions=["export"])
    def export_csv(self, request, queryset):
        response = registrations_csv(queryset)
        record_export(queryset, actor=request.user.get_username(), operator_name=operator_from_request(request), actor_id=request.user.pk)
        return response

    def has_export_permission(self, request):
        return request.user.has_perm("registrations.view_team") and request.user.has_perm("registrations.view_member")


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    """View-only audit browser: even a superuser cannot edit or delete through admin."""

    list_display = ("created_at", "action", "reported_operator", "actor", "team_id", "member_id", "channel", "changed")
    list_filter = ("action", "channel", "changed", "created_at")
    search_fields = ("operator_name", "actor", "=actor_id", "=team_id", "=member_id")
    date_hierarchy = "created_at"
    ordering = ("-created_at", "-pk")
    list_per_page = 50
    actions = None
    fields = ("created_at", "action", "reported_operator", "actor", "actor_id", "team_id", "member_id", "channel",
              "changed", "before_snapshot", "after_snapshot")
    readonly_fields = fields

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="اسم المنظم (مدخل يدوياً)", ordering="operator_name")
    def reported_operator(self, obj):
        return obj.operator_name or "— (لم يُسجّل الاسم)"

    @admin.display(description="Before")
    def before_snapshot(self, obj):
        return format_html('<pre style="white-space:pre-wrap">{}</pre>', json.dumps(obj.before, ensure_ascii=False, indent=2))

    @admin.display(description="After")
    def after_snapshot(self, obj):
        return format_html('<pre style="white-space:pre-wrap">{}</pre>', json.dumps(obj.after, ensure_ascii=False, indent=2))

    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(request, extra_context)
        response["Cache-Control"] = "no-store, private"
        return response

    def change_view(self, request, object_id, form_url="", extra_context=None):
        response = super().change_view(request, object_id, form_url, extra_context)
        response["Cache-Control"] = "no-store, private"
        return response
