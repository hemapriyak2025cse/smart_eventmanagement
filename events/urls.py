from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("events/", views.events_list, name="events_list"),
    path("events/<int:event_id>/", views.event_detail, name="event_detail"),
    path("events/create/", views.create_event_view, name="create_event"),
    path("events/<int:event_id>/edit/", views.edit_event_view, name="edit_event"),
    path("events/<int:event_id>/delete/", views.delete_event_view, name="delete_event"),
    path("events/<int:event_id>/book/", views.book_ticket_view, name="book_ticket"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("my-tickets/", views.my_tickets_view, name="my_tickets"),
    path("admin-dashboard/", views.admin_dashboard_view, name="admin_dashboard"),
    path("admin-dashboard/events/<int:event_id>/attendees/", views.event_attendees_view, name="event_attendees"),
    path("scan/", views.scan_qr_view, name="scan_qr"),
]
