from django.core.management.base import BaseCommand
from events.models import User, Event

DEFAULT_EVENTS = [
    {
        "title": "Community Clean-Up Drive",
        "description": "Join us to clean up the city park and surrounding streets. Gloves and bags provided.",
        "venue": "City Central Park, Block 5",
        "event_date": "2025-08-10",
        "event_time": "08:00",
        "capacity": 100,
    },
    {
        "title": "Urban Gardening Workshop",
        "description": "Learn how to grow vegetables in small urban spaces. Seeds and pots included.",
        "venue": "Community Hall, Green Street",
        "event_date": "2025-08-18",
        "event_time": "10:00",
        "capacity": 50,
    },
    {
        "title": "SDG 11 Awareness Seminar",
        "description": "A seminar on sustainable cities, smart infrastructure, and community development.",
        "venue": "City Library Auditorium",
        "event_date": "2025-09-05",
        "event_time": "14:00",
        "capacity": 200,
    },
    {
        "title": "Local Culture & Arts Fair",
        "description": "Celebrate local artists, musicians, and food vendors in a vibrant community fair.",
        "venue": "Town Square Plaza",
        "event_date": "2025-09-20",
        "event_time": "11:00",
        "capacity": 300,
    },
    {
        "title": "Youth Tech Hackathon",
        "description": "A 12-hour hackathon for youth to build tech solutions for urban community problems.",
        "venue": "Innovation Hub, Tech Park",
        "event_date": "2025-10-04",
        "event_time": "09:00",
        "capacity": 80,
    },
]


class Command(BaseCommand):
    help = "Seed default admin account and sample events"

    def handle(self, *args, **kwargs):
        if not User.objects.filter(email="admin@event.com").exists():
            admin = User.objects.create_user("admin@event.com", "Admin", "admin123", role="admin")
            self.stdout.write("Default admin created: admin@event.com / admin123")
        else:
            admin = User.objects.get(email="admin@event.com")
            self.stdout.write("Admin already exists.")

        created = 0
        for data in DEFAULT_EVENTS:
            if not Event.objects.filter(title=data["title"]).exists():
                Event.objects.create(created_by=admin, **data)
                created += 1
        self.stdout.write(f"{created} default event(s) created.")
