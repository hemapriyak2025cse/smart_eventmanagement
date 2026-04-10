from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import User, Event, Ticket, Attendance
from .forms import RegisterForm, LoginForm, EventForm
from .qr_utils import generate_qr
from .email_utils import send_booking_confirmation


def admin_required(view_func):
    from functools import wraps
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != "admin":
            messages.error(request, "Admin access required.")
            return redirect("index")
        return view_func(request, *args, **kwargs)
    return wrapper


def _dashboard_stats():
    return {
        "total_events": Event.objects.count(),
        "total_users": User.objects.filter(role="participant").count(),
        "total_tickets": Ticket.objects.count(),
        "total_attended": Attendance.objects.count(),
    }


def index(request):
    return render(request, "events/index.html", {"stats": _dashboard_stats()})


def events_list(request):
    search = request.GET.get("search", "")
    qs = Event.objects.select_related("created_by")
    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(venue__icontains=search) | Q(description__icontains=search))
    return render(request, "events/events.html", {"events": qs.order_by("event_date"), "search": search})


def register_view(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        if User.objects.filter(email=d["email"]).exists():
            messages.error(request, "Email already registered.")
        else:
            user = User.objects.create_user(d["email"], d["name"], d["password"], d["role"])
            messages.success(request, "Registration successful! Please log in.")
            return redirect("login")
    return render(request, "events/register.html", {"form": form})


def login_view(request):
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = authenticate(request, username=form.cleaned_data["email"],
                            password=form.cleaned_data["password"])
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.name}!")
            return redirect("admin_dashboard" if user.role == "admin" else "index")
        messages.error(request, "Invalid email or password.")
    return render(request, "events/login.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect("index")


def event_detail(request, event_id):
    event = get_object_or_404(Event.objects.select_related("created_by"), pk=event_id)
    return render(request, "events/event_detail.html", {"event": event})


@login_required
@admin_required
def create_event_view(request):
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)
        event.created_by = request.user
        event.save()
        messages.success(request, "Event created successfully.")
        return redirect("admin_dashboard")
    return render(request, "events/create_event.html", {"form": form})


@login_required
@admin_required
def edit_event_view(request, event_id):
    event = get_object_or_404(Event, pk=event_id)
    form = EventForm(request.POST or None, instance=event)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Event updated successfully.")
        return redirect("admin_dashboard")
    return render(request, "events/edit_event.html", {"form": form, "event": event})


@login_required
@admin_required
def delete_event_view(request, event_id):
    if request.method == "POST":
        get_object_or_404(Event, pk=event_id).delete()
        messages.info(request, "Event deleted.")
    return redirect("admin_dashboard")


@login_required
def book_ticket_view(request, event_id):
    if request.method != "POST":
        return redirect("event_detail", event_id=event_id)
    event = get_object_or_404(Event, pk=event_id)
    if Ticket.objects.filter(user=request.user, event=event).exists():
        messages.error(request, "You have already booked a ticket for this event.")
        return redirect("event_detail", event_id=event_id)
    if event.registrations() >= event.capacity:
        messages.error(request, "Event is fully booked.")
        return redirect("event_detail", event_id=event_id)
    ticket = Ticket.objects.create(user=request.user, event=event)
    generate_qr(ticket.ticket_uid)
    send_booking_confirmation(request.user.email, request.user.name, event.title,
                              str(event.event_date), str(event.event_time),
                              event.venue, ticket.ticket_uid)
    messages.success(request, f"Ticket booked! Your Ticket ID: {ticket.ticket_uid}")
    return redirect("my_tickets")


@login_required
def my_tickets_view(request):
    tickets = Ticket.objects.filter(user=request.user).select_related("event").order_by("-booked_at")
    return render(request, "events/my_tickets.html", {"tickets": tickets})


@login_required
@admin_required
def admin_dashboard_view(request):
    return render(request, "events/admin_dashboard.html", {
        "events": Event.objects.select_related("created_by").order_by("event_date"),
        "stats": _dashboard_stats(),
        "users": User.objects.all().order_by("created_at"),
    })


@login_required
@admin_required
def event_attendees_view(request, event_id):
    event = get_object_or_404(Event, pk=event_id)
    tickets = list(Ticket.objects.filter(event=event).select_related("user").prefetch_related("attendance"))
    attended_count = sum(1 for t in tickets if t.is_attended())
    return render(request, "events/attendees.html", {"event": event, "tickets": tickets, "attended_count": attended_count})


@login_required
@admin_required
def scan_qr_view(request):
    result = None
    if request.method == "POST":
        uid = request.POST.get("ticket_uid", "").strip().upper()
        ticket = Ticket.objects.filter(ticket_uid=uid).select_related("user", "event").first()
        if not ticket:
            result = {"ok": False, "msg": "Invalid ticket."}
        elif Attendance.objects.filter(ticket=ticket).exists():
            result = {"ok": False, "msg": f"Already checked in: {ticket.user.name} for '{ticket.event.title}'."}
        else:
            Attendance.objects.create(ticket=ticket)
            result = {"ok": True, "msg": f"✅ Checked in: {ticket.user.name} for '{ticket.event.title}'."}
    return render(request, "events/scan_qr.html", {"result": result})
