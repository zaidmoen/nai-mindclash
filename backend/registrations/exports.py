"""CSV presentation and spreadsheet-injection protection."""
import csv
from django.http import HttpResponse


def safe_cell(value):
    text = "" if value is None else str(value)
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


def registrations_csv(queryset):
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

