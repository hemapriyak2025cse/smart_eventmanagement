# 🏙️ Smart Event Management Platform
### Aligned with SDG 11: Sustainable Cities and Communities

A full-stack web application built with Python (Flask) + SQLite for managing
community events, ticket booking, QR code generation, and attendance tracking.

---

## 📁 Folder Structure

```
smart_event_platform/
├── app.py              # Flask routes and application entry point
├── database.py         # SQLite schema initialization
├── models.py           # CRUD operations for all entities
├── qr_utils.py         # QR code generation + webcam scan (optional)
├── email_utils.py      # Email confirmation via SMTP
├── templates/
│   ├── base.html       # Shared layout with navbar
│   ├── index.html      # Homepage with event listing + search
│   ├── login.html
│   ├── register.html
│   ├── event_detail.html
│   ├── create_event.html
│   ├── edit_event.html
│   ├── admin_dashboard.html
│   ├── my_tickets.html
│   ├── attendees.html
│   └── scan_qr.html
├── static/
│   ├── css/style.css
│   └── qrcodes/        # Auto-generated QR code images
├── requirements.txt
└── README.md
```

---

## 🗄️ Database Schema

### `users`
| Column     | Type    | Description                    |
|------------|---------|--------------------------------|
| id         | INTEGER | Primary key                    |
| name       | TEXT    | Full name                      |
| email      | TEXT    | Unique email (login)           |
| password   | TEXT    | SHA-256 hashed password        |
| role       | TEXT    | `admin` or `participant`       |
| created_at | TEXT    | Registration timestamp         |

### `events`
| Column      | Type    | Description                   |
|-------------|---------|-------------------------------|
| id          | INTEGER | Primary key                   |
| title       | TEXT    | Event name                    |
| description | TEXT    | Event details                 |
| venue       | TEXT    | Location                      |
| event_date  | TEXT    | Date (YYYY-MM-DD)             |
| event_time  | TEXT    | Time (HH:MM)                  |
| capacity    | INTEGER | Max attendees                 |
| created_by  | INTEGER | FK → users.id                 |

### `tickets`
| Column     | Type | Description                          |
|------------|------|--------------------------------------|
| id         | INTEGER | Primary key                       |
| ticket_uid | TEXT    | Unique MD5 hash (used in QR code) |
| user_id    | INTEGER | FK → users.id                     |
| event_id   | INTEGER | FK → events.id                    |
| booked_at  | TEXT    | Booking timestamp                 |

### `attendance`
| Column     | Type    | Description                    |
|------------|---------|--------------------------------|
| id         | INTEGER | Primary key                    |
| ticket_uid | TEXT    | FK → tickets.ticket_uid        |
| scanned_at | TEXT    | Check-in timestamp             |

---

## 🚀 Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the application
```bash
python app.py
```

### 3. Open in browser
```
http://127.0.0.1:5000
```

### Default Admin Account
- **Email:** admin@event.com
- **Password:** admin123

---

## ⚙️ How the System Works

### Step 1 — User Registration & Login
- Users register as `participant` or `admin`
- Passwords are SHA-256 hashed before storage
- Sessions track login state and role

### Step 2 — Event Management (Admin)
- Admins create events with title, venue, date/time, and capacity
- Events can be edited or deleted from the dashboard
- Dashboard shows live stats: total events, users, tickets, check-ins

### Step 3 — Ticket Booking (Participant)
- Participants browse events and click "Book My Ticket"
- System checks capacity and prevents duplicate bookings
- A unique `ticket_uid` (MD5 hash) is generated per booking
- A QR code image is saved to `static/qrcodes/<ticket_uid>.png`
- Optional: confirmation email is sent via SMTP

### Step 4 — QR Code Display
- Participants view their tickets on the "My Tickets" page
- Each ticket shows the QR code image to present at the event entrance

### Step 5 — Attendance Tracking (Admin)
- Admin visits `/scan` and enters the Ticket ID (simulated scan)
- System validates the ticket and marks attendance (prevents duplicates)
- Attendees list per event shows who checked in vs. pending

### Step 6 — Dashboard Analytics
- Admin dashboard shows aggregate stats across all events
- Per-event attendee table with check-in status

---

## 📧 Email Notifications (Optional)

Set environment variables before running:
```bash
set SMTP_USER=your_email@gmail.com
set SMTP_PASS=your_app_password
```
> Use a Gmail App Password (not your main password). Enable 2FA first.

---

## 📷 Webcam QR Scanning (Optional)

Install extra dependencies:
```bash
pip install opencv-python pyzbar
```
Then uncomment the webcam code in `qr_utils.py` and integrate
`scan_qr_from_webcam()` into the scan route in `app.py`.

---

## 🌍 SDG 11 Connection

This platform supports **Sustainable Cities and Communities** by:
- Enabling efficient management of community events
- Reducing paper-based ticketing with digital QR codes
- Improving participation tracking for civic and cultural events
- Providing accessible tools for local event organizers
