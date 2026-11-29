import csv

from django.contrib import admin
from django.db.models import Count
from django.http import HttpResponse

from .models import Member, Team


def safe_cell(value):
    text = "" if value is None else str(value)
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


class MemberInline(admin.TabularInline):
    model = Member
    extra = 0
    can_delete = False
    fields = ("is_leader", "full_name", "student_id", "major", "whatsapp", "academic_year")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "registration_code", "status", "member_count", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("name", "members__full_name", "members__student_id", "leader_email")
    readonly_fields = ("registration_code", "name", "leader_email", "consent_at", "created_at")
    fields = ("registration_code", "name", "leader_email", "status", "consent_at", "created_at")
    inlines = [MemberInline]
    actions = ["approve", "reject", "export_csv"]

    def has_add_permission(self, request):
        return False

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(total_members=Count("members"))

    @admin.display(description="Members", ordering="total_members")
    def member_count(self, obj):
        return obj.total_members

    @admin.action(description="Approve selected registrations", permissions=["change"])
    def approve(self, request, queryset):
        queryset.update(status=Team.Status.APPROVED)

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
        writer.writerow(["Registration code", "Team", "Status", "Role", "Full name", "Student ID", "Major", "WhatsApp", "Academic year", "Leader email"])
        for team in queryset.prefetch_related("members"):
            for member in team.members.all():
                writer.writerow([safe_cell(v) for v in (
                    team.registration_code, team.name, team.status,
                    "Leader" if member.is_leader else "Member", member.full_name,
                    member.student_id, member.major, member.whatsapp, member.academic_year,
                    team.leader_email if member.is_leader else "",
                )])
        return response

    def has_export_permission(self, request):
        return request.user.has_perm("registrations.view_team") and request.user.has_perm("registrations.view_member")
