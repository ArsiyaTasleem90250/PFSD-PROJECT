from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import AdminProfile, CitizenProfile, Election, ElectionObserverProfile, IssueReport, ObserverNote


class ElectionMonitoringTests(TestCase):
    def setUp(self):
        self.user_model = get_user_model()
        self.citizen = self.user_model.objects.create_user(
            username="citizen1",
            password="StrongPass123!",
            first_name="Asha",
            last_name="Kumar",
            role=self.user_model.Roles.CITIZEN,
        )
        self.observer = self.user_model.objects.create_user(
            username="observer1",
            password="StrongPass123!",
            first_name="Ravi",
            last_name="Menon",
            role=self.user_model.Roles.OBSERVER,
        )
        self.election = Election.objects.create(
            title="State Assembly Election 2026",
            constituency="Central Zone",
            polling_date=date(2026, 5, 15),
            status=Election.Status.LIVE,
            description="Statewide election monitoring and civic reporting process.",
        )

    def test_homepage_loads(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Election Monitoring")

    def test_role_tables_are_created_for_existing_users(self):
        self.assertTrue(CitizenProfile.objects.filter(user=self.citizen, username="citizen1").exists())
        self.assertTrue(
            ElectionObserverProfile.objects.filter(user=self.observer, username="observer1").exists()
        )

    def test_citizen_can_submit_issue_report(self):
        self.client.force_login(self.citizen)
        response = self.client.post(
            reverse("issue_report"),
            {
                "election": self.election.id,
                "category": IssueReport.Category.DELAY,
                "priority": IssueReport.Priority.HIGH,
                "location": "Ward 12 Community Hall",
                "description": "Voting started 45 minutes late due to missing staff.",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(IssueReport.objects.count(), 1)
        self.assertEqual(IssueReport.objects.first().reported_by, self.citizen)

    def test_observer_can_submit_observer_note(self):
        self.client.force_login(self.observer)
        response = self.client.post(
            reverse("observer_note_create"),
            {
                "election": self.election.id,
                "polling_station": "Govt School Booth 4",
                "summary": "Queue management remained stable",
                "severity": ObserverNote.Severity.INFO,
                "details": "Queues were orderly and accessibility support was available.",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ObserverNote.objects.count(), 1)
        self.assertEqual(ObserverNote.objects.first().observer, self.observer)

    def test_citizen_cannot_access_observer_note_form(self):
        self.client.force_login(self.citizen)
        response = self.client.get(reverse("observer_note_create"), follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertRedirects(response, reverse("dashboard"))

    def test_dashboard_loads_for_authenticated_user(self):
        self.client.force_login(self.citizen)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Operational Dashboard")

    def test_admin_role_available_during_signup(self):
        response = self.client.post(
            reverse("signup"),
            {
                "first_name": "Riya",
                "last_name": "Sharma",
                "username": "adminuser",
                "email": "admin@example.com",
                "role": self.user_model.Roles.ADMIN,
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        created_user = self.user_model.objects.get(username="adminuser")
        self.assertEqual(created_user.role, self.user_model.Roles.ADMIN)
        self.assertTrue(created_user.is_staff)
        self.assertTrue(created_user.is_active_now)
        self.assertTrue(AdminProfile.objects.filter(user=created_user, username="adminuser").exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), created_user.id)
        self.assertContains(response, "Operational Dashboard")
