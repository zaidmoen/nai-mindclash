"""Read-only selectors shared by organizer views and exports."""
from django.db.models import Count, F, Q
from .models import Member, Team


def annotated_teams(queryset):
    return queryset.exclude(name_key__startswith=Team.ASSIGNED_PREFIX).annotate(
        total_members=Count("members", distinct=True),
        paid_count=Count("members", filter=Q(members__paid_at__isnull=False), distinct=True),
    )


def registration_stats(all_teams):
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
    return stats


def filter_registrations(all_teams, params):
    teams = all_teams
    query = params.get("q", "").strip()
    if query:
        matching = Team.objects.filter(Q(name__icontains=query) | Q(members__full_name__icontains=query) | Q(members__student_id__icontains=query) | Q(members__whatsapp__icontains=query)).values("pk")
        teams = teams.filter(pk__in=matching)
    mode = params.get("filter", "")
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
        teams = teams.filter(paid_count__lt=F("total_members"))
    elif mode == "pending":
        teams = teams.filter(status=Team.Status.PENDING)
    elif mode == "ready":
        teams = teams.filter(total_members=4, paid_count=4, status=Team.Status.APPROVED)
    selected = params.get("team")
    if selected and selected.isdigit():
        teams = teams.filter(pk=selected)
    return teams, query, mode, selected


def available_individuals(all_teams):
    return all_teams.filter(name_key__startswith=Team.SOLO_PREFIX,
                            status=Team.Status.PENDING, total_members=1).prefetch_related("members")
