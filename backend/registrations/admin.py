import csv

from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction, models
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils import timezone
from django.utils.html import format_html
from .serializers import MemberSerializer, clean_text
from django.db.models import Count, Q
from django.http import HttpResponse
from rest_framework.exceptions import ValidationError

from .models import Member, Team
from .dashboard import build_dashboard


def safe_cell(value):
    text = "" if value is None else str(value)
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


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
        if value == Team.Status.APPROVED and self.instance.members.count() != 4:
            raise forms.ValidationError("Complete the four-person roster before approval.")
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
        return super().get_queryset(request).exclude(name_key__startswith=Team.ASSIGNED_PREFIX).annotate(total_members=Count("members", distinct=True), paid_count=Count("members", filter=Q(members__paid_at__isnull=False), distinct=True))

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
        can_add = can_team and request.user.has_perm("registrations.add_member")
        can_assign = can_team and can_pay
        if request.method == "POST":
            action = request.POST.get("action")
            team_id = request.POST.get("team")
            try:
                with transaction.atomic():
                    team = get_object_or_404(Team.objects.select_for_update(), pk=team_id)
                    if team.name_key.startswith(Team.ASSIGNED_PREFIX):
                        raise ValueError("This individual registration has already been assigned.")
                    if action in ("assign_individual", "form_team"):
                        if not can_assign:
                            raise PermissionDenied
                        if request.POST.get("consent") != "on":
                            raise ValueError("Confirm the students agreed to the assignment.")
                        if action == "assign_individual":
                            if team.is_individual or team.status != Team.Status.PENDING or team.members.count() != 3:
                                raise ValueError("Choose a pending team of exactly three members.")
                            source_ids = [request.POST.get("individual")]
                        else:
                            if not team.is_individual or team.status != Team.Status.PENDING:
                                raise ValueError("Choose a pending individual registration.")
                            source_ids = request.POST.getlist("individuals")
                            if len(source_ids) != 3 or not request.user.has_perm("registrations.add_team"):
                                raise ValueError("Select three additional individuals and ensure team creation permission.")
                            if str(team.pk) in source_ids:
                                raise ValueError("Select four different individuals.")
                            name = clean_text(request.POST.get("new_team_name", ""))
                            if len(name) > 80 or len(name.casefold()) > 255 or name.casefold().startswith((Team.SOLO_PREFIX, Team.ASSIGNED_PREFIX)):
                                raise ValueError("Choose a valid team name.")
                        if any(not str(value).isdigit() for value in source_ids) or len(set(source_ids)) != len(source_ids):
                            raise ValueError("Choose distinct individual registrations.")
                        sources = list(Team.objects.select_for_update().filter(pk__in=source_ids).order_by("pk"))
                        if len(sources) != len(source_ids) or any(not source.is_individual or source.status != Team.Status.PENDING or source.members.count() != 1 for source in sources):
                            raise ValueError("One of these individuals is no longer available.")
                        if action == "form_team":
                            if team.members.count() != 1:
                                raise ValueError("The selected individual is no longer available.")
                            sources.insert(0, team)
                            team = Team.objects.create(name=name, name_key=name.casefold(), leader_email=team.leader_email, consent_at=timezone.now())
                            team_id = team.pk
                        for index, source in enumerate(sources):
                            member = source.members.get()
                            member.team = team
                            member.is_leader = action == "form_team" and index == 0
                            member.save(update_fields=["team", "is_leader"])
                            # Retain the original receipt, email and consent for organizer audit.
                            source.name_key = f"{Team.ASSIGNED_PREFIX}{team.pk}:{source.registration_id.hex}"
                            source.save(update_fields=["name_key"])
                        messages.success(request, "تم استكمال الفريق مع الاحتفاظ ببيانات الدفع.")
                    elif action in ("pay_member", "unpay_member", "pay_team"):
                        if not can_pay:
                            raise PermissionDenied
                        members = team.members.all()
                        if action != "pay_team":
                            members = members.filter(pk=request.POST.get("member"))
                            if not members.exists():
                                raise ValueError("Unknown member.")
                        if action == "unpay_member":
                            members.update(paid_at=None, paid_by="")
                        else:
                            members.filter(paid_at__isnull=True).update(paid_at=timezone.now(), paid_by=request.user.get_username())
                        messages.success(request, "Payment status updated.")
                    elif action == "add_member":
                        if not can_add:
                            raise PermissionDenied
                        if team.status == Team.Status.REJECTED or team.members.count() != 3:
                            raise ValueError("Only a non-rejected three-person team can receive a fourth member.")
                        if request.POST.get("consent") != "on":
                            raise ValueError("Confirm the student's consent first.")
                        serializer = MemberSerializer(data={k: request.POST.get(k, "") for k in ("full_name", "student_id", "major", "whatsapp")})
                        if not serializer.is_valid():
                            raise ValueError("Invalid member details: " + "; ".join(f"{k}: {', '.join(map(str, v))}" for k, v in serializer.errors.items()))
                        Member.objects.create(team=team, **serializer.validated_data)
                        messages.success(request, "Fourth member added. Their fee is not yet confirmed.")
                    elif action in ("approve", "reject", "pending"):
                        if not can_team:
                            raise PermissionDenied
                        if action == "approve" and team.members.count() != 4:
                            raise ValueError("A team needs four members before approval.")
                        team.status = {"approve": Team.Status.APPROVED, "reject": Team.Status.REJECTED, "pending": Team.Status.PENDING}[action]
                        team.save(update_fields=["status"])
                        messages.success(request, "Registration status updated.")
                    else:
                        raise ValueError("Unknown action.")
            except IntegrityError:
                messages.error(request, "This student is already registered.")
            except (ValueError, TypeError, ValidationError) as error:
                messages.error(request, str(error))
            from urllib.parse import urlencode
            params = {"team": team_id} if team_id and str(team_id).isdigit() else {}
            return redirect(reverse("admin:mindclash_operations") + ("?" + urlencode(params) if params else ""))
        if request.method != "GET":
            from django.http import HttpResponseNotAllowed
            return HttpResponseNotAllowed(["GET", "POST"])
        from django.core.paginator import Paginator
        all_teams = self.get_queryset(request)
        stats = {
            "teams": all_teams.exclude(name_key__startswith=Team.SOLO_PREFIX).count(),
            "individuals": all_teams.filter(name_key__startswith=Team.SOLO_PREFIX, status=Team.Status.PENDING).count(),
            "students": Member.objects.count(),
            "missing": all_teams.filter(total_members=3).exclude(status=Team.Status.REJECTED).count(),
            "complete": all_teams.filter(total_members=4).count(),
            "paid": Member.objects.filter(paid_at__isnull=False).count(),
            "unpaid": Member.objects.filter(paid_at__isnull=True).count(),
            "fully_paid": all_teams.filter(total_members=4, paid_count=4).count(),
            "ready": all_teams.filter(total_members=4, paid_count=4, status=Team.Status.APPROVED).count(),
        }
        teams = all_teams
        query = request.GET.get("q", "").strip()
        if query:
            matching = Team.objects.filter(Q(name__icontains=query) | Q(members__full_name__icontains=query) | Q(members__student_id__icontains=query) | Q(members__whatsapp__icontains=query)).values("pk")
            teams = teams.filter(pk__in=matching)
        mode = request.GET.get("filter", "")
        if mode == "individuals":
            teams = teams.filter(name_key__startswith=Team.SOLO_PREFIX)
        elif mode == "missing":
            teams = teams.filter(total_members=3).exclude(status=Team.Status.REJECTED)
        elif mode == "complete":
            teams = teams.filter(total_members=4)
        elif mode == "paid":
            teams = teams.filter(total_members=4, paid_count=4)
        elif mode == "payments":
            teams = teams.filter(paid_count__gt=0)
        elif mode == "unpaid":
            teams = teams.filter(paid_count__lt=models.F("total_members"))
        elif mode == "pending":
            teams = teams.filter(status=Team.Status.PENDING)
        elif mode == "ready":
            teams = teams.filter(total_members=4, paid_count=4, status=Team.Status.APPROVED)
        selected = request.GET.get("team")
        if selected and selected.isdigit():
            teams = teams.filter(pk=selected)
        if request.GET.get("export") == "csv":
            if not self.has_export_permission(request):
                raise PermissionDenied
            return self.export_csv(request, teams)
        page = Paginator(teams.order_by("-created_at", "-pk").prefetch_related("members"), 25).get_page(request.GET.get("page"))
        individuals = list(all_teams.filter(name_key__startswith=Team.SOLO_PREFIX, status=Team.Status.PENDING, total_members=1).prefetch_related("members")) if can_assign else []
        context = {**self.admin_site.each_context(request), "title": "MINDCLASH Operations", "opts": self.model._meta,
                   "stats": stats, "page": page, "query": query, "mode": mode, "selected": selected or "",
                   "can_pay": can_pay, "can_team": can_team, "can_add": can_add, "can_assign": can_assign, "can_form": can_assign and request.user.has_perm("registrations.add_team"), "individuals": individuals, "can_export": self.has_export_permission(request),
                   **build_dashboard(request, stats)}
        response = TemplateResponse(request, "admin/registrations/operations.html", context)
        response["Cache-Control"] = "no-store, private"
        return response

    @admin.action(description="Reject selected registrations", permissions=["change"])
    def reject(self, request, queryset):
        queryset.update(status=Team.Status.REJECTED)

    @admin.action(description="Export selected teams and members to CSV", permissions=["export"])
    def export_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="mindclash-registrations.csv"'
        response["Cache-Control"] = "no-store"
        response.write("\ufeff")
        writer = csv.writer(response)
        writer.writerow(["Registration code", "Team", "Status", "Role", "Full name", "Student ID", "Major", "WhatsApp", "Academic year", "Leader email", "Fee confirmed", "Confirmed at", "Confirmed by"])
        for team in queryset.prefetch_related("members"):
            for member in team.members.all():
                writer.writerow([safe_cell(v) for v in (
                    team.registration_code, team.name, team.status,
                    "Leader" if member.is_leader else "Member", member.full_name,
                    member.student_id, member.major, member.whatsapp, member.academic_year,
                    team.leader_email if member.is_leader else "",
                    "Yes" if member.paid_at else "No", member.paid_at, member.paid_by,
                )])
        return response

    def has_export_permission(self, request):
        return request.user.has_perm("registrations.view_team") and request.user.has_perm("registrations.view_member")
