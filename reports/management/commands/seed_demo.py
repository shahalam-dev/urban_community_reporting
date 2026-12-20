from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from reports.models import Report

SAMPLES = [
    ("Overflowing bins at bus stop", "Bins have not been emptied for a week and smell badly.", "waste", "Bus stop, Jalan Tun Razak", 3.1579, 101.7116, "new"),
    ("Broken streetlight in alley", "The alley is completely dark at night and feels unsafe.", "unsafe", "Back lane near Jalan Alor", 3.1456, 101.7087, "in_progress"),
    ("No ramp at clinic entrance", "Wheelchair users cannot enter the clinic, only stairs.", "access", "Community clinic, Kampung Baru", 3.1650, 101.7030, "new"),
    ("Illegal dumping near river", "Furniture and rubbish dumped beside the river bank.", "waste", "Sungai Klang, near Masjid Jamek", 3.1494, 101.6958, "resolved"),
    ("Damaged pedestrian crossing", "Crossing signal not working, cars do not stop.", "unsafe", "Jalan Ampang crossing", 3.1595, 101.7123, "in_progress"),
    ("Blocked tactile paving", "Motorbikes parked on the yellow paving for blind people.", "access", "Pavement outside Pasar Seni LRT", 3.1426, 101.6955, "new"),
    ("Fallen tree branch on path", "Large branch blocking the jogging path after the storm.", "unsafe", "Taman Tasik Titiwangsa", 3.1790, 101.7060, "resolved"),
    ("Recycling bins full", "Recycling area is full, people leave bags on the ground.", "waste", "Recycling point, Bangsar", 3.1290, 101.6790, "new"),
]


class Command(BaseCommand):
    help = "Create demo users and sample reports for the presentation."

    def add_arguments(self, parser):
        parser.add_argument("--password", required=True, help="Password for both demo accounts")

    def handle(self, *args, **options):
        password = options["password"]

        citizen, _ = User.objects.get_or_create(username="demo_citizen")
        citizen.set_password(password)
        citizen.save()

        staff, _ = User.objects.get_or_create(username="demo_staff")
        staff.is_staff = True
        staff.set_password(password)
        staff.save()

        created = 0
        for title, description, category, location, lat, lng, status in SAMPLES:
            _, was_created = Report.objects.get_or_create(
                title=title,
                reporter=citizen,
                defaults={
                    "description": description,
                    "category": category,
                    "location": location,
                    "latitude": lat,
                    "longitude": lng,
                    "status": status,
                },
            )
            created += was_created

        self.stdout.write(self.style.SUCCESS(f"Demo users ready. {created} new sample reports created."))