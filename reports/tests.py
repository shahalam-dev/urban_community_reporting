from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Report


class ReportTests(TestCase):
    def setUp(self):
        self.citizen = User.objects.create_user(username="citizen", password="TestPass123!")
        self.other = User.objects.create_user(username="other", password="TestPass123!")

    def make_report(self, user, title):
        return Report.objects.create(
            title=title,
            description="Test description",
            category="waste",
            location="Test street",
            latitude=3.139003,
            longitude=101.686855,
            reporter=user,
        )

    def test_report_page_needs_login(self):
        response = self.client.get(reverse("report_create"))
        self.assertEqual(response.status_code, 302)

    def test_new_report_status_is_new(self):
        report = self.make_report(self.citizen, "Full bin")
        self.assertEqual(report.status, "new")

    def test_my_reports_shows_only_my_reports(self):
        self.make_report(self.citizen, "My bin report")
        self.make_report(self.other, "Someone else report")
        self.client.login(username="citizen", password="TestPass123!")
        response = self.client.get(reverse("my_reports"))
        self.assertContains(response, "My bin report")
        self.assertNotContains(response, "Someone else report")

    def test_staff_page_blocks_citizens(self):
        self.client.login(username="citizen", password="TestPass123!")
        response = self.client.get(reverse("staff_reports"))
        self.assertEqual(response.status_code, 302)

    def test_api_blocks_citizens(self):
        self.client.login(username="citizen", password="TestPass123!")
        response = self.client.get(reverse("api_reports"))
        self.assertEqual(response.status_code, 302)

    def test_api_returns_json_for_staff(self):
        User.objects.create_user(username="staff", password="TestPass123!", is_staff=True)
        self.make_report(self.citizen, "Full bin")
        self.client.login(username="staff", password="TestPass123!")
        response = self.client.get(reverse("api_reports"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)


    def test_login_locks_after_5_wrong_passwords(self):
        for _ in range(5):
            self.client.post(reverse("login"), {"username": "citizen", "password": "wrong"})
        self.client.post(reverse("login"), {"username": "citizen", "password": "TestPass123!"})
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_citizen_report_limit_per_hour(self):
        for i in range(5):
            self.make_report(self.citizen, f"Report {i}")
        self.client.login(username="citizen", password="TestPass123!")
        self.client.post(reverse("report_create"), {"title": "Sixth", "description": "d", "category": "waste", "location": "x"})
        self.assertEqual(Report.objects.filter(reporter=self.citizen).count(), 5)

    def test_citizen_can_support_and_undo(self):
        report = self.make_report(self.other, "Full bin")
        self.client.login(username="citizen", password="TestPass123!")
        url = reverse("report_support", args=[report.id])
        self.client.post(url)
        self.assertEqual(report.supporters.count(), 1)
        self.client.post(url)
        self.assertEqual(report.supporters.count(), 0)

    def test_citizen_cannot_support_own_report(self):
        report = self.make_report(self.citizen, "My bin")
        self.client.login(username="citizen", password="TestPass123!")
        self.client.post(reverse("report_support", args=[report.id]))
        self.assertEqual(report.supporters.count(), 0)

    def test_community_page_hides_reporter_name(self):
        secret = User.objects.create_user(username="hidden_name", password="TestPass123!")
        self.make_report(secret, "Full bin")
        self.client.login(username="citizen", password="TestPass123!")
        response = self.client.get(reverse("community_reports"))
        self.assertContains(response, "Full bin")
        self.assertNotContains(response, "hidden_name")

    def test_staff_sees_most_supported_first(self):
        User.objects.create_user(username="staff", password="TestPass123!", is_staff=True)
        popular = self.make_report(self.other, "Popular report")
        self.make_report(self.other, "Newer report")
        popular.supporters.add(self.citizen)
        self.client.login(username="staff", password="TestPass123!")
        response = self.client.get(reverse("staff_reports"))
        self.assertEqual(response.context["reports"][0], popular)

    def test_nearby_shows_only_close_open_reports(self):
        self.make_report(self.other, "Close bin")
        far = self.make_report(self.other, "Far bin")
        far.latitude = 3.2
        far.save()
        done = self.make_report(self.other, "Fixed bin")
        done.status = "resolved"
        done.save()
        self.client.login(username="citizen", password="TestPass123!")
        response = self.client.get(
            reverse("nearby_reports"), {"lat": "3.139500", "lng": "101.686855", "category": "waste"}
        )
        self.assertEqual([r["title"] for r in response.json()["reports"]], ["Close bin"])

    def test_nearby_ignores_bad_location(self):
        self.client.login(username="citizen", password="TestPass123!")
        response = self.client.get(reverse("nearby_reports"), {"lat": "nan", "lng": "abc"})
        self.assertEqual(response.json()["reports"], [])
