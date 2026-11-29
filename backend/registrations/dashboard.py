"""Read-only organizer dashboard data, accessed after staff permission checks."""
from datetime import timedelta
from math import ceil

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone

from .models import Member, Team


def build_dashboard(request, stats):
    raw_days = request.GET.get("days", "7")
    days = int(raw_days) if raw_days in {"7", "14", "30"} else 7
    today = timezone.localdate()
    start = today - timedelta(days=days - 1)
    # Count registration records over time, including organizer-created teams.
    daily = dict(Team.objects.filter(created_at__date__gte=start, created_at__date__lte=today)
                 .annotate(day=TruncDate("created_at")).values("day")
                 .annotate(total=Count("pk")).order_by("day").values_list("day", "total"))
    count = Team.objects.filter(created_at__date__lt=start).count()
    values = []
    for offset in range(days):
        day = start + timedelta(days=offset)
        count += daily.get(day, 0)
        values.append((day, count))
    ceiling = max(5, ceil(max(value for _, value in values) / 5) * 5)
    points = []
    for index, (day, value) in enumerate(values):
        points.append({"date": day, "count": value,
                       "x": f"{44 + index * 616 / (days - 1):.1f}",
                       "y": f"{184 - value * 148 / ceiling:.1f}"})
    line = "M " + " L ".join(f"{point['x']} {point['y']}" for point in points)
    ticks = [{"y": f"{184 - i * 148 / 5:.1f}", "label": str(ceiling * i // 5)} for i in range(6)]
    labels = [point for i, point in enumerate(points) if i % max(1, ceil((days - 1) / 6)) == 0 or i == days - 1]
    ranges = []
    for value in (7, 14, 30):
        params = request.GET.copy()
        params["days"] = str(value)
        params.pop("export", None)
        ranges.append({"days": value, "active": value == days, "url": "?" + params.urlencode()})

    three = Team.objects.annotate(size=Count("members")).filter(size=3).count()
    other = max(0, stats["teams"] - stats["complete"] - three)
    denominator = stats["teams"] or 1
    four_percent = round(stats["complete"] * 100 / denominator)
    three_percent = round(three * 100 / denominator)
    payment_rate = round(stats["paid"] * 100 / (stats["students"] or 1))

    activity = [{"kind": "registration", "team": team.name, "team_id": team.pk,
                 "at": team.created_at} for team in Team.objects.exclude(name_key__startswith=Team.ASSIGNED_PREFIX).order_by("-created_at")[:6]]
    activity.extend({"kind": "payment", "team": member.team.name, "team_id": member.team_id,
                     "at": member.paid_at} for member in
                    Member.objects.filter(paid_at__isnull=False).select_related("team").order_by("-paid_at")[:6])
    activity.sort(key=lambda event: event["at"], reverse=True)
    return {"chart_points": points, "chart_line": line,
            "chart_area": line + " L 660 184 L 44 184 Z", "chart_ticks": ticks,
            "chart_labels": labels, "chart_ranges": ranges, "chart_days": days,
            "chart_window_count": sum(daily.values()),
            "size_three": three, "size_other": other, "size_four_percent": four_percent,
            "size_three_percent": three_percent, "size_three_stop": min(100, four_percent + three_percent),
            "payment_rate": payment_rate, "recent_activity": activity[:6]}
