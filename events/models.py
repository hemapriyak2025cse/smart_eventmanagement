from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
import uuid, hashlib


class UserManager(BaseUserManager):
    def create_user(self, email, name, password, role="participant"):
        user = self.model(email=self.normalize_email(email), name=name, role=role)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password):
        user = self.create_user(email, name, password, role="admin")
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [("admin", "Admin"), ("participant", "Participant")]
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="participant")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]
    objects = UserManager()

    def __str__(self):
        return self.email


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    venue = models.CharField(max_length=200)
    event_date = models.DateField()
    event_time = models.TimeField()
    capacity = models.PositiveIntegerField(default=100)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="events")
    created_at = models.DateTimeField(auto_now_add=True)

    def registrations(self):
        return self.tickets.count()

    def __str__(self):
        return self.title


def generate_ticket_uid(user_id, event_id):
    base = f"{user_id}-{event_id}-{uuid.uuid4()}"
    return hashlib.md5(base.encode()).hexdigest().upper()


class Ticket(models.Model):
    ticket_uid = models.CharField(max_length=64, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tickets")
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="tickets")
    booked_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.ticket_uid:
            self.ticket_uid = generate_ticket_uid(self.user_id, self.event_id)
        super().save(*args, **kwargs)

    def is_attended(self):
        return hasattr(self, "attendance")

    def __str__(self):
        return self.ticket_uid


class Attendance(models.Model):
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name="attendance",
                                  to_field="ticket_uid")
    scanned_at = models.DateTimeField(auto_now_add=True)
