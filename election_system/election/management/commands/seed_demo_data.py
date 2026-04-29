from datetime import date

from django.core.management.base import BaseCommand

from election.models import CustomUser, Election, ElectionUpdate, IssueReport, ObserverNote


class Command(BaseCommand):
    help = "Create professional demo data for the election monitoring platform."

    def handle(self, *args, **options):
        admin_user, _ = CustomUser.objects.get_or_create(
            username="admin_demo",
            defaults={
                "first_name": "Aarav",
                "last_name": "Mehta",
                "email": "admin.demo@example.com",
                "role": CustomUser.Roles.ADMIN,
                "is_staff": True,
                "is_active_now": True,
            },
        )
        if not admin_user.check_password("AdminDemo123!"):
            admin_user.set_password("AdminDemo123!")
            admin_user.role = CustomUser.Roles.ADMIN
            admin_user.is_staff = True
            admin_user.is_active_now = True
            admin_user.save()

        citizens = []
        for user_data in [
            ("citizen_demo1", "Priya", "Nair", "priya.demo@example.com"),
            ("citizen_demo2", "Rahul", "Verma", "rahul.demo@example.com"),
            ("citizen_demo3", "Sneha", "Iyer", "sneha.demo@example.com"),
        ]:
            username, first_name, last_name, email = user_data
            user, _ = CustomUser.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email,
                    "role": CustomUser.Roles.CITIZEN,
                    "is_active_now": True,
                },
            )
            if not user.check_password("CitizenDemo123!"):
                user.set_password("CitizenDemo123!")
                user.role = CustomUser.Roles.CITIZEN
                user.is_active_now = True
                user.save()
            citizens.append(user)

        observers = []
        for user_data in [
            ("observer_demo1", "Neel", "Shah", "observer.one@example.com"),
            ("observer_demo2", "Kavya", "Reddy", "observer.two@example.com"),
        ]:
            username, first_name, last_name, email = user_data
            user, _ = CustomUser.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email,
                    "role": CustomUser.Roles.OBSERVER,
                    "is_active_now": True,
                },
            )
            if not user.check_password("ObserverDemo123!"):
                user.set_password("ObserverDemo123!")
                user.role = CustomUser.Roles.OBSERVER
                user.is_active_now = True
                user.save()
            observers.append(user)

        elections = []
        for election_data in [
            {
                "title": "National Assembly Election 2026",
                "constituency": "North Central Constituency",
                "polling_date": date(2026, 5, 12),
                "status": Election.Status.LIVE,
                "description": "Nationwide assembly election with live monitoring and verified citizen reporting.",
            },
            {
                "title": "Urban Local Body Election 2026",
                "constituency": "Metro South Zone",
                "polling_date": date(2026, 6, 3),
                "status": Election.Status.UPCOMING,
                "description": "Upcoming local election with focus on accessibility, transparency, and field preparedness.",
            },
            {
                "title": "State Council By-Election 2026",
                "constituency": "Riverfront District",
                "polling_date": date(2026, 4, 18),
                "status": Election.Status.COMPLETED,
                "description": "Completed by-election retained for public reporting history and audit visibility.",
            },
        ]:
            election, _ = Election.objects.get_or_create(
                title=election_data["title"],
                defaults=election_data,
            )
            elections.append(election)

        for update_data in [
            (
                elections[0],
                "Polling commenced on schedule",
                "All live booths opened on time and field observers confirmed early-stage compliance.",
            ),
            (
                elections[0],
                "Accessibility desks activated",
                "Help desks and wheelchair access counters are active across key polling stations.",
            ),
            (
                elections[1],
                "Training schedule released",
                "The observer deployment and staff orientation calendar has been published for the upcoming election.",
            ),
            (
                elections[1],
                "Booth preparation review underway",
                "Election teams are validating logistics, signage, and communication readiness.",
            ),
            (
                elections[2],
                "Final compliance summary published",
                "The completed by-election report is now available with turnout and issue-resolution highlights.",
            ),
        ]:
            election, title, content = update_data
            ElectionUpdate.objects.get_or_create(
                election=election,
                title=title,
                defaults={
                    "content": content,
                    "posted_by": admin_user,
                },
            )

        report_rows = [
            (
                elections[0],
                citizens[0],
                IssueReport.Category.DELAY,
                "Ward 10 Government School",
                "Polling staff arrival was delayed, causing a late start at the station.",
                IssueReport.Priority.HIGH,
                IssueReport.Status.UNDER_REVIEW,
            ),
            (
                elections[0],
                citizens[1],
                IssueReport.Category.ACCESSIBILITY,
                "Community Hall Booth 2",
                "The ramp access near the entrance was blocked during the morning session.",
                IssueReport.Priority.MEDIUM,
                IssueReport.Status.RESOLVED,
            ),
            (
                elections[0],
                citizens[2],
                IssueReport.Category.MISINFORMATION,
                "Market Area Help Desk",
                "Incorrect voter list timing information was being circulated near the polling queue.",
                IssueReport.Priority.HIGH,
                IssueReport.Status.ESCALATED,
            ),
            (
                elections[1],
                citizens[0],
                IssueReport.Category.TECHNICAL,
                "Zonal Operations Center",
                "The preliminary public notice board failed to sync with the latest schedule revision.",
                IssueReport.Priority.LOW,
                IssueReport.Status.SUBMITTED,
            ),
            (
                elections[2],
                citizens[1],
                IssueReport.Category.VIOLATION,
                "Riverfront School Booth 5",
                "Campaign materials were displayed too close to the restricted perimeter.",
                IssueReport.Priority.CRITICAL,
                IssueReport.Status.RESOLVED,
            ),
            (
                elections[0],
                observers[0],
                IssueReport.Category.SAFETY,
                "Booth Cluster C",
                "Crowd movement near the secondary entry required additional queue management support.",
                IssueReport.Priority.MEDIUM,
                IssueReport.Status.UNDER_REVIEW,
            ),
        ]

        for report_data in report_rows:
            election, reported_by, category, location, description, priority, status = report_data
            IssueReport.objects.get_or_create(
                election=election,
                reported_by=reported_by,
                category=category,
                location=location,
                defaults={
                    "description": description,
                    "priority": priority,
                    "status": status,
                },
            )

        note_rows = [
            (
                elections[0],
                observers[0],
                "Central Girls School Booth 8",
                "Queue discipline remained stable",
                "Voter movement was orderly and volunteers guided senior citizens without disruption.",
                ObserverNote.Severity.INFO,
            ),
            (
                elections[0],
                observers[1],
                "Industrial Estate Booth 3",
                "Temporary congestion at entrance",
                "A short crowding period was observed during peak time and was resolved after queue diversion.",
                ObserverNote.Severity.CAUTION,
            ),
            (
                elections[1],
                observers[0],
                "Metro South Coordination Office",
                "Preparation review flagged signage gaps",
                "Directional signage and voter assistance boards need stronger placement before polling day.",
                ObserverNote.Severity.CAUTION,
            ),
            (
                elections[2],
                observers[1],
                "Riverfront School Booth 5",
                "Perimeter compliance breach documented",
                "Campaign display material was recorded within the controlled perimeter before removal.",
                ObserverNote.Severity.MAJOR,
            ),
        ]

        for note_data in note_rows:
            election, observer, polling_station, summary, details, severity = note_data
            ObserverNote.objects.get_or_create(
                election=election,
                observer=observer,
                polling_station=polling_station,
                summary=summary,
                defaults={
                    "details": details,
                    "severity": severity,
                },
            )

        self.stdout.write(self.style.SUCCESS("Demo data created successfully."))
