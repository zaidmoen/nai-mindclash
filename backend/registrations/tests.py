from copy import deepcopy

from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase

from .models import Member, Team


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

    def test_team_size_is_always_four(self):
        for size in (2, 3, 5, 6):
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

    def test_config_requires_exactly_four(self):
        response = self.client.get("/api/v1/registration/config/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["min_team_size"], 4)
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
