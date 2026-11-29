from copy import deepcopy

from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase

from .models import Member, Team


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class OrganizerDashboardTests(APITestCase):
    url = "/admin/registrations/team/operations/"

    def setUp(self):
        from django.contrib.auth import get_user_model
        self.organizer = get_user_model().objects.create_superuser("dashboard-test")
        self.client.force_login(self.organizer)

    def test_empty_dashboard_renders_without_invented_metrics(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["payment_rate"], 0)
        self.assertEqual(response.context["stats"]["teams"], 0)
        self.assertEqual(response.context["recent_activity"], [])
        self.assertContains(response, "donut-empty")
        self.assertIn("no-store", response["Cache-Control"])

    def test_real_payment_and_roster_metrics(self):
        from django.utils import timezone
        team = Team.objects.create(name="Dashboard Team", name_key="dashboard team",
                                   leader_email="test@example.com", consent_at=timezone.now())
        for index in range(3):
            Member.objects.create(team=team, full_name=f"Test {index}", student_id=f"8000000{index}",
                                  major="AI", whatsapp=f"+97059000000{index}", is_leader=index == 0,
                                  paid_at=timezone.now() if index < 2 else None)
        response = self.client.get(self.url)
        self.assertEqual(response.context["stats"]["paid"], 2)
        self.assertEqual(response.context["stats"]["students"], 3)
        self.assertEqual(response.context["payment_rate"], 67)
        self.assertEqual(response.context["size_three"], 1)
        self.assertEqual(response.context["size_four_percent"], 0)
        self.assertEqual(response.context["chart_points"][-1]["count"], 1)
        self.assertEqual(len(response.context["recent_activity"]), 3)
        payments = self.client.get(self.url, {"filter": "payments"})
        self.assertEqual(payments.context["page"].paginator.count, 1)
        fully_paid = self.client.get(self.url, {"filter": "paid"})
        self.assertEqual(fully_paid.context["page"].paginator.count, 0)

    def test_ranges_and_invalid_range_keep_dashboard_functional(self):
        for value, expected in (("7", 7), ("14", 14), ("30", 30), ("invalid", 7)):
            with self.subTest(value=value):
                response = self.client.get(self.url, {"days": value, "q": "Example"})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(len(response.context["chart_points"]), expected)
                self.assertTrue(all("q=Example" in item["url"] for item in response.context["chart_ranges"]))

    def test_anonymous_cannot_read_dashboard(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_staff_without_member_permission_cannot_read_metrics(self):
        from django.contrib.auth import get_user_model
        from django.contrib.auth.models import Permission
        staff = get_user_model().objects.create_user("limited-dashboard", is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="view_team", content_type__app_label="registrations"))
        self.client.force_login(staff)
        self.assertEqual(self.client.get(self.url).status_code, 403)


@override_settings(REGISTRATION_OPEN=True)
class RegistrationTests(APITestCase):
    url = "/api/v1/registrations/"

    def setUp(self):
        cache.clear()
        self.payload = {
            "team_name": "Example Team", "team_size": 4,
            "leader": {
                "full_name": "Example Leader", "student_id": "10000001",
                "major": "Computer Science", "whatsapp": "+970590000001",
                "email": "leader@example.com", "academic_year": 3,
            },
            "members": [
                {"full_name": "Example Member A", "student_id": "10000002", "major": "AI", "whatsapp": "+970590000002"},
                {"full_name": "Example Member B", "student_id": "10000003", "major": "Engineering", "whatsapp": "+970590000003"},
                {"full_name": "Example Member C", "student_id": "10000004", "major": "Mathematics", "whatsapp": "+970590000004"},
            ],
            "consent": True, "information_accurate": True,
        }

    def test_registration(self):
        response = self.client.post(self.url, self.payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Member.objects.count(), 4)
        self.assertEqual(Member.objects.filter(is_leader=True).count(), 1)
        self.assertEqual(response.data["status"], "pending")
        self.assertNotIn("leader", response.data)

    def test_duplicate_student_rolls_back(self):
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 201)
        other = deepcopy(self.payload)
        other["team_name"] = "Different Team"
        other["leader"]["student_id"] = "10000005"
        self.assertEqual(self.client.post(self.url, other, format="json").status_code, 409)
        self.assertEqual(Team.objects.count(), 1)
        self.assertEqual(Member.objects.count(), 4)

    def test_duplicate_name_case_insensitive(self):
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 201)
        other = deepcopy(self.payload)
        other["team_name"] = "  EXAMPLE   TEAM  "
        other["leader"]["student_id"] = "10000005"
        other["members"][0]["student_id"] = "10000006"
        other["members"][1]["student_id"] = "10000007"
        other["members"][2]["student_id"] = "10000008"
        self.assertEqual(self.client.post(self.url, other, format="json").status_code, 409)

    def test_invalid_roster(self):
        self.payload["members"].pop()
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 400)
        self.assertFalse(Team.objects.exists())

    def test_invalid_team_sizes(self):
        for size in (2, 5, 6):
            with self.subTest(size=size):
                payload = deepcopy(self.payload)
                payload["team_size"] = size
                response = self.client.post(self.url, payload, format="json")
                self.assertEqual(response.status_code, 400)
                self.assertIn("team_size", response.data)
        self.assertFalse(Team.objects.exists())

    def test_extra_member_is_rejected(self):
        self.payload["members"].append({
            "full_name": "Extra Member", "student_id": "10000009",
            "major": "AI", "whatsapp": "+970590000009",
        })
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 400)
        self.assertFalse(Team.objects.exists())

    def test_config_allows_provisional_three(self):
        response = self.client.get("/api/v1/registration/config/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["min_team_size"], 3)
        self.assertEqual(response.data["max_team_size"], 4)

    def test_accuracy_required(self):
        self.payload["information_accurate"] = False
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 400)

    def test_duplicate_in_same_team(self):
        self.payload["members"][0]["student_id"] = self.payload["leader"]["student_id"]
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 400)

    def test_member_whatsapp_required(self):
        del self.payload["members"][0]["whatsapp"]
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 400)

    def test_invalid_phone(self):
        self.payload["members"][0]["whatsapp"] = "123"
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 400)

    def test_consent_required(self):
        self.payload["consent"] = False
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 400)

    @override_settings(REGISTRATION_OPEN=False)
    def test_closed(self):
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 403)

    def test_no_public_listing(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_provisional_team(self):
        self.payload["team_size"] = 3
        self.payload["members"].pop()
        response = self.client.post(self.url, self.payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["missing_members"], 1)
        self.assertEqual(Member.objects.count(), 3)

    def test_operations_requires_login(self):
        self.assertEqual(self.client.get("/organizers/").status_code, 302)
        self.assertEqual(self.client.get("/admin/registrations/team/operations/").status_code, 302)

    def test_organizer_completion_and_payment(self):
        from django.contrib.auth import get_user_model
        self.payload["team_size"] = 3
        fourth = self.payload["members"].pop()
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 201)
        team = Team.objects.get()
        self.client.force_login(get_user_model().objects.create_superuser("organizer", password="test-password"))
        url = "/admin/registrations/team/operations/"
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.post(url, {"team": team.pk, "action": "approve"})
        team.refresh_from_db()
        self.assertEqual(team.status, "pending")
        self.client.post(url, {"team": team.pk, "action": "pay_team"})
        self.assertEqual(team.members.filter(paid_at__isnull=False).count(), 3)
        self.client.post(url, {"team": team.pk, "action": "add_member", "consent": "on", **fourth})
        self.assertEqual(team.members.count(), 4)
        self.assertEqual(team.members.filter(paid_at__isnull=False).count(), 3)
        self.client.post(url, {"team": team.pk, "action": "approve"})
        team.refresh_from_db()
        self.assertEqual(team.status, "approved")
        self.client.post(url, {"team": team.pk, "action": "pay_team"})
        self.assertEqual(team.members.filter(paid_at__isnull=False).count(), 4)

    def test_individual_registration_and_assignment(self):
        from django.contrib.auth import get_user_model
        payload = deepcopy(self.payload)
        payload.update(team_size=1, team_name="", members=[])
        payload["leader"]["student_id"] = "10000009"
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["roster_status"], "awaiting_assignment")
        solo = Team.objects.get(name_key__startswith=Team.SOLO_PREFIX)
        self.payload["team_size"] = 3
        self.payload["members"].pop()
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 201)
        team = Team.objects.exclude(pk=solo.pk).get()
        self.client.force_login(get_user_model().objects.create_superuser("solo-organizer"))
        url = "/admin/registrations/team/operations/"
        self.client.post(url, {"team": solo.pk, "action": "pay_team"})
        self.client.post(url, {"team": team.pk, "action": "assign_individual", "individual": solo.pk, "consent": "on"})
        self.assertEqual(team.members.count(), 4)
        self.assertTrue(team.members.get(student_id="10000009").paid_at)
        solo.refresh_from_db()
        self.assertTrue(solo.name_key.startswith(Team.ASSIGNED_PREFIX))
        self.assertEqual(solo.members.count(), 0)
