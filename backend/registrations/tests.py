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
        self.client.post(url, {"operator_name": "Test Organizer", "team": team.pk, "action": "approve"})
        team.refresh_from_db()
        self.assertEqual(team.status, "pending")
        self.client.post(url, {"operator_name": "Test Organizer", "team": team.pk, "action": "pay_team"})
        self.assertEqual(team.members.filter(paid_at__isnull=False).count(), 3)
        self.client.post(url, {"operator_name": "Test Organizer", "team": team.pk, "action": "add_member", "consent": "on", **fourth})
        self.assertEqual(team.members.count(), 4)
        self.assertEqual(team.members.filter(paid_at__isnull=False).count(), 3)
        self.client.post(url, {"operator_name": "Test Organizer", "team": team.pk, "action": "approve"})
        team.refresh_from_db()
        self.assertEqual(team.status, "approved")
        self.client.post(url, {"operator_name": "Test Organizer", "team": team.pk, "action": "pay_team"})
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
        self.client.post(url, {"operator_name": "Test Organizer", "team": solo.pk, "action": "pay_team"})
        self.client.post(url, {"operator_name": "Test Organizer", "team": team.pk, "action": "assign_individual", "individual": solo.pk, "consent": "on"})
        self.assertEqual(team.members.count(), 4)
        self.assertTrue(team.members.get(student_id="10000009").paid_at)
        solo.refresh_from_db()
        self.assertTrue(solo.name_key.startswith(Team.ASSIGNED_PREFIX))
        self.assertEqual(solo.members.count(), 0)


    def test_form_team_preserves_four_individuals_and_receipts(self):
        from django.utils import timezone
        from .services.organizer import OrganizerInput, OrganizerPermissions, execute_command
        solos = []
        for index in range(4):
            payload = deepcopy(self.payload)
            payload.update(team_size=1, team_name="", members=[])
            payload["leader"]["student_id"] = str(90000000 + index)
            self.assertEqual(self.client.post(self.url, payload, format="json").status_code, 201)
            solos.append(Member.objects.get(student_id=payload["leader"]["student_id"]).team)
        first = solos[0].members.get()
        first.paid_at = timezone.now()
        first.paid_by = "cashier"
        first.save(update_fields=["paid_at", "paid_by"])
        original_ids = [item.registration_id for item in solos]
        permissions = OrganizerPermissions(True, True, True, True)
        result = execute_command(OrganizerInput(
            action="form_team", team=str(solos[0].pk),
            individuals=tuple(str(item.pk) for item in solos[1:]),
            name="New Assembly", consent=True,
        ), permissions, "organizer", operator_name="Test Organizer")
        team = Team.objects.get(pk=result.team_id)
        self.assertEqual(team.members.count(), 4)
        self.assertEqual(team.members.filter(is_leader=True).get().pk, first.pk)
        self.assertEqual(team.members.get(pk=first.pk).paid_by, "cashier")
        self.assertEqual(team.members.get(pk=first.pk).paid_at, first.paid_at)
        self.assertEqual(Team.objects.filter(registration_id__in=original_ids, name_key__startswith=Team.ASSIGNED_PREFIX).count(), 4)
        self.assertEqual(Member.objects.count(), 4)

    def test_payment_is_idempotent_and_permission_checked(self):
        from django.core.exceptions import PermissionDenied
        from .services.organizer import OrganizerInput, OrganizerPermissions, execute_command
        self.assertEqual(self.client.post(self.url, self.payload, format="json").status_code, 201)
        team = Team.objects.get()
        command = OrganizerInput(action="pay_team", team=str(team.pk))
        with self.assertRaises(PermissionDenied):
            execute_command(command, OrganizerPermissions(True, False, False, False), "unauthorized", operator_name="Test Organizer")
        self.assertFalse(team.members.filter(paid_at__isnull=False).exists())
        permissions = OrganizerPermissions(True, True, True, True)
        execute_command(command, permissions, "first", operator_name="First Organizer")
        original = list(team.members.order_by("pk").values_list("paid_at", "paid_by"))
        execute_command(command, permissions, "second", operator_name="Second Organizer")
        self.assertEqual(list(team.members.order_by("pk").values_list("paid_at", "paid_by")), original)

    def test_assignment_rejects_duplicate_sources_without_mutating(self):
        from .domain import RuleViolation
        from .services.organizer import OrganizerInput, OrganizerPermissions, execute_command
        payload = deepcopy(self.payload)
        payload.update(team_size=1, team_name="", members=[])
        self.assertEqual(self.client.post(self.url, payload, format="json").status_code, 201)
        solo = Team.objects.get()
        with self.assertRaises(RuleViolation):
            execute_command(OrganizerInput(action="form_team", team=str(solo.pk),
                individuals=(str(solo.pk), str(solo.pk), str(solo.pk)),
                consent=True, name="Invalid Assembly"),
                OrganizerPermissions(True, True, True, True), "organizer", operator_name="Test Organizer")
        solo.refresh_from_db()
        self.assertTrue(solo.is_individual)
        self.assertEqual(solo.members.count(), 1)
        self.assertEqual(Team.objects.count(), 1)


from django.test import SimpleTestCase
from .domain import RuleViolation, clean_text, normalize_phone, validate_team_name, validate_registration


class DomainPolicyTests(SimpleTestCase):
    def test_normalization_without_database(self):
        self.assertEqual(clean_text("  Alpha   Team "), "Alpha Team")
        self.assertEqual(normalize_phone("059 123 4567"), "+970591234567")
        self.assertEqual(normalize_phone("00970 59 123 4567"), "+970591234567")
        with self.assertRaises(RuleViolation):
            normalize_phone("123")

    def test_reserved_names_rejected(self):
        for prefix in (Team.SOLO_PREFIX, Team.ASSIGNED_PREFIX):
            with self.assertRaises(RuleViolation):
                validate_team_name(prefix + "test")

    def test_individual_contract_and_duplicate_students(self):
        draft = {"team_size": 1, "team_name": "", "leader": {"student_id": "123456"},
                 "members": [], "consent": True, "information_accurate": True}
        validate_registration(draft)
        draft.update(team_size=3, team_name="Example", members=[{"student_id": "123456"}, {"student_id": "123457"}])
        with self.assertRaises(RuleViolation) as captured:
            validate_registration(draft)
        self.assertEqual(captured.exception.field, "members")


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class AuditTrailTests(APITestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        from django.utils import timezone
        from .services.organizer import OrganizerPermissions

        self.actor = get_user_model().objects.create_superuser("audit-organizer")
        self.permissions = OrganizerPermissions(True, True, True, True)
        self.team = Team.objects.create(name="Audit Team", name_key="audit team",
                                        leader_email="private@example.com", consent_at=timezone.now())
        self.member = Member.objects.create(team=self.team, full_name="Private Name",
                                            student_id="80000123", major="AI",
                                            whatsapp="+970591234567", is_leader=True)

    def execute(self, action, **kwargs):
        from .services.organizer import OrganizerInput, execute_command
        return execute_command(OrganizerInput(action=action, team=str(self.team.pk), **kwargs),
                               self.permissions, self.actor.get_username(), operator_name="Test Organizer", actor_id=self.actor.pk)

    def test_payment_records_actor_before_after_and_noop(self):
        from .models import AuditEvent
        self.execute("pay_member", member=str(self.member.pk))
        event = AuditEvent.objects.get()
        self.assertEqual(event.actor, self.actor.get_username())
        self.assertEqual(event.actor_id, str(self.actor.pk))
        self.assertEqual(event.operator_name, "Test Organizer")
        self.assertEqual(event.member_id, self.member.pk)
        before = event.before[str(self.team.pk)]["members"][0]
        after = event.after[str(self.team.pk)]["members"][0]
        self.assertIsNone(before["paid_at"])
        self.assertIsNotNone(after["paid_at"])
        self.assertTrue(event.changed)
        self.assertNotIn("private@example.com", str(event.after))
        self.assertNotIn("80000123", str(event.after))
        self.assertNotIn("+970591234567", str(event.after))
        self.execute("pay_member", member=str(self.member.pk))
        self.assertFalse(AuditEvent.objects.first().changed)
        self.execute("unpay_member", member=str(self.member.pk))
        self.assertIsNone(AuditEvent.objects.first().after[str(self.team.pk)]["members"][0]["paid_at"])

    def test_audit_failure_rolls_back_payment(self):
        from unittest.mock import patch
        from .models import AuditEvent
        with patch("registrations.services.organizer.append_event", side_effect=RuntimeError("audit unavailable")):
            with self.assertRaises(RuntimeError):
                self.execute("pay_team")
        self.member.refresh_from_db()
        self.assertIsNone(self.member.paid_at)
        self.assertFalse(AuditEvent.objects.exists())

    def test_invalid_operation_is_not_logged_as_success(self):
        from .domain import RuleViolation
        from .models import AuditEvent
        with self.assertRaises(RuleViolation):
            self.execute("approve")
        self.assertFalse(AuditEvent.objects.exists())

    def test_assignment_captures_source_and_destination(self):
        from django.utils import timezone
        from .models import AuditEvent
        for index in range(2):
            Member.objects.create(team=self.team, full_name="Example",
                                  student_id=str(81000100 + index), major="AI",
                                  whatsapp="+970590000000")
        source = Team.objects.create(name="Individual: Example", name_key=Team.SOLO_PREFIX + "audit-test",
                                     leader_email="solo@example.com", consent_at=timezone.now())
        member = Member.objects.create(team=source, full_name="Example",
                                       student_id="81000200", major="AI", whatsapp="+970590000001",
                                       is_leader=True, paid_at=timezone.now(), paid_by="cashier")
        self.execute("assign_individual", individual=str(source.pk), consent=True)
        event = AuditEvent.objects.get()
        self.assertEqual(event.member_id, member.pk)
        self.assertEqual(event.before[str(source.pk)]["members"][0]["id"], member.pk)
        self.assertEqual(event.after[str(source.pk)]["members"], [])
        self.assertIn(member.pk, [row["id"] for row in event.after[str(self.team.pk)]["members"]])
        member.refresh_from_db()
        self.assertEqual(member.paid_by, "cashier")

    def test_native_admin_status_delete_and_export_are_audited(self):
        from .models import AuditEvent
        from .services.admin_mutations import change_team_statuses, delete_registrations
        from .services.audit import record_export
        kwargs = {"actor": self.actor.get_username(), "operator_name": "Test Organizer", "actor_id": self.actor.pk}
        change_team_statuses([self.team.pk], Team.Status.REJECTED, **kwargs)
        event = AuditEvent.objects.get(action="reject")
        self.assertEqual(event.before[str(self.team.pk)]["status"], "pending")
        self.assertEqual(event.after[str(self.team.pk)]["status"], "rejected")
        record_export(Team.objects.filter(pk=self.team.pk), **kwargs)
        self.assertEqual(AuditEvent.objects.get(action="export_csv").after, {"registration_count": 1})
        team_id = self.team.pk
        delete_registrations([team_id], **kwargs)
        event = AuditEvent.objects.get(action="delete_team")
        self.assertEqual(event.team_id, team_id)
        self.assertEqual(event.after, {})
        self.assertFalse(Team.objects.filter(pk=team_id).exists())

    def test_audit_browser_is_permission_gated_and_read_only(self):
        from django.contrib.auth import get_user_model
        from django.urls import reverse
        from .models import AuditEvent
        self.execute("pay_team")
        event = AuditEvent.objects.get()
        url = reverse("admin:registrations_auditevent_changelist")
        detail = reverse("admin:registrations_auditevent_change", args=[event.pk])
        self.client.force_login(self.actor)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.get(detail).status_code, 200)
        self.assertEqual(self.client.post(detail, {"actor": "tampered"}).status_code, 403)
        event.refresh_from_db()
        self.assertEqual(event.actor, self.actor.get_username())
        staff = get_user_model().objects.create_user("staff-without-audit", is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.get(url).status_code, 403)


    def test_shared_account_requires_fresh_operator_for_every_operation(self):
        from .models import AuditEvent
        self.client.force_login(self.actor)
        url = "/admin/registrations/team/operations/"
        command = {"team": self.team.pk, "action": "pay_member", "member": self.member.pk}
        response = self.client.post(url, command)
        self.assertContains(response, "operator_name")
        self.member.refresh_from_db()
        self.assertIsNone(self.member.paid_at)
        self.assertFalse(AuditEvent.objects.exists())
        response = self.client.post(url, {**command, "operator_name": "  أحمد   محمد  "})
        self.assertEqual(response.status_code, 302)
        self.member.refresh_from_db()
        self.assertEqual(self.member.paid_by, "أحمد محمد")
        event = AuditEvent.objects.get()
        self.assertEqual(event.operator_name, "أحمد محمد")
        self.assertEqual(event.actor, self.actor.get_username())
        response = self.client.post(url, {**command, "action": "unpay_member", "operator_name": "   "})
        self.assertContains(response, "operator_name")
        self.member.refresh_from_db()
        self.assertIsNotNone(self.member.paid_at)
        self.client.post(url, {**command, "action": "unpay_member", "operator_name": "Another Organizer"})
        self.assertEqual(AuditEvent.objects.first().operator_name, "Another Organizer")

    def test_export_requires_operator_and_get_does_not_download(self):
        from .models import AuditEvent
        self.client.force_login(self.actor)
        url = "/admin/registrations/team/operations/"
        response = self.client.get(url, {"export": "csv"})
        self.assertNotIn("text/csv", response["Content-Type"])
        self.assertFalse(AuditEvent.objects.exists())
        self.assertContains(self.client.post(url, {"action": "export_csv"}), "operator_name")
        response = self.client.post(url, {"action": "export_csv", "operator_name": "Test Exporter"})
        self.assertIn("text/csv", response["Content-Type"])
        self.assertEqual(AuditEvent.objects.get(action="export_csv").operator_name, "Test Exporter")
