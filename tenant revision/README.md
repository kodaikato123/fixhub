# FixHub - Dormitory Management System

> **🎉 Latest Updates (January 17, 2026):**
> - ✅ Fixed FAQ creation errors
> - ✅ Fixed report submission issues  
> - ✅ Implemented archive system for resolved reports
> - ✅ Enhanced data integrity on user deletion
> - 📖 See [FIXES_DOCUMENTATION.md](FIXES_DOCUMENTATION.md) for details

## Table of Contents
- [Overview](#overview)
- [Recent Updates](#recent-updates)
- [System Architecture](#system-architecture)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Installation & Setup](#installation--setup)
- [User Roles & Permissions](#user-roles--permissions)
- [Core Modules](#core-modules)
- [Database Schema](#database-schema)
- [Security](#security)
- [API Endpoints](#api-endpoints)

---

## Recent Updates

### Bug Fixes & Enhancements (January 2026)

#### 🐛 Critical Bugs Fixed:
1. **FAQ Creation Error** - Fixed missing `created_by` field causing IntegrityError
2. **Report Submission Error** - Removed non-existent `title` field reference
3. **User Deletion Issues** - Changed CASCADE to SET_NULL to preserve report data
4. **Archive System** - Implemented complete archive workflow for resolved reports

#### ✨ New Features:
- **Archive System**: Move completed reports to separate archive
- **Bulk Archive**: Archive multiple reports at once
- **Restore Reports**: Unarchive reports if needed
- **Enhanced Filtering**: Advanced filters for archived reports
- **Statistics Dashboard**: Visual stats for archived items

For complete documentation see:
- [FIXES_DOCUMENTATION.md](FIXES_DOCUMENTATION.md) - Detailed fix analysis
- [ARCHIVE_SYSTEM_LOGIC.md](ARCHIVE_SYSTEM_LOGIC.md) - Archive system workflow
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Quick setup guide
- [VISUAL_ARCHITECTURE.md](VISUAL_ARCHITECTURE.md) - Visual diagrams

---

## Overview

**FixHub** is a comprehensive Django-based dormitory management system designed to streamline communication and service management between tenants, landlords, and maintenance staff. The platform provides real-time chat, maintenance request tracking, rule enforcement, emergency alerts, and administrative tools.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENT LAYER                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐           │
│  │ Tenant   │  │ Landlord │  │ Maintenance Staff│           │
│  │ Browser  │  │ Browser  │  │ Browser          │           │
│  └──────────┘  └──────────┘  └──────────────────┘           │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌────────────────────────────────────────────────────────────┐
│               APPLICATION LAYER (Django)                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Authentication & Authorization                       │  │
│  │ - Login/Logout  - Registration  - Password Reset     │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Core Business Logic                                  │  │
│  │ - Maintenance Requests  - Negotiations               │  │
│  │ - Warnings & Blocking   - Dorm Rules                 │  │
│  │ - Announcements         - Emergency Alerts           │  │
│  │ - Chat System           - Profile Management         │  │
│  │ - Printable Receipts    - Private Messaging          │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Middleware                                           │  │
│  │ - Blocked User Check  - CSRF Protection              │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   DATABASE   │  │ FILE STORAGE │  │ NOTIFICATION │
│   (SQLite)   │  │   (Media)    │  │   SERVICE    │
│              │  │              │  │  (Channels)  │
└──────────────┘  └──────────────┘  └──────────────┘
```

---

## Features

### For Tenants
- ✅ Register and create account
- ✅ Submit maintenance requests
- ✅ View and edit pending requests
- ✅ Print receipts for approved requests
- ✅ Participate in group chat and private messaging
- ✅ View announcements and dorm rules
- ✅ Check-in/Check-out tracking
- ✅ View warning history
- ✅ Submit appeals for blocked accounts
- ✅ Report emergencies

### For Landlords
- ✅ Approve/Decline maintenance requests
- ✅ View and print service receipts
- ✅ View tenant management table (Room #, Status, Date Occupied)
- ✅ Issue warnings to tenants
- ✅ Block/Unblock tenant accounts
- ✅ Review and manage appeals
- ✅ Create and manage dorm rules
- ✅ Post announcements
- ✅ Create additional landlord accounts
- ✅ View all tenant profiles
- ✅ Manage blocked tenants list
- ✅ View all emergency reports
- ✅ Private messaging with tenants

### System-Wide
- ✅ Real-time group chat for all users
- ✅ Private messaging system with unread counts
- ✅ Printable service receipts and reports
- ✅ Emergency alerts on login page
- ✅ Role-based access control
- ✅ Toast notifications for important actions
- ✅ Responsive Bootstrap UI
- ✅ Profile picture management
- ✅ Search and filter functionality

---

## Technology Stack

### Backend
- **Framework:** Django 4.2.7
- **Database:** SQLite3 (can migrate to PostgreSQL/MySQL)
- **Authentication:** Django Auth System
- **ORM:** Django ORM

### Frontend
- **UI Framework:** Bootstrap 5.1.3
- **Icons:** Font Awesome 6.0.0
- **JavaScript:** Vanilla JS (with jQuery for legacy features)

### Additional Libraries
- **Django Channels:** Real-time chat (optional)
- **Pillow:** Image processing for profile pictures
- **Django Messages:** Flash notifications

---

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- virtualenv (recommended)

### Step-by-Step Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "tenant revision"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py makemigrations private_chat
   python manage.py migrate
   ```

5. **Create superuser (landlord account)**
   ```bash
   python manage.py createsuperuser
   ```
   Or use the shell:
   ```bash
   python manage.py shell
   ```
   ```python
   from accounts.models import User
   User.objects.create_user(username='admin', password='admin123', email='admin@fixhub.com', role='landlord')
   ```

6. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Navigate to: `http://127.0.0.1:8000/`
   - Login with created landlord account
   - Tenants can register via the signup page

---

## User Roles & Permissions

### Tenant
- **Can:**
  - Register for an account
  - Submit and edit maintenance requests (until approved)
  - Print receipts for approved requests
  - View their own requests and warnings
  - Participate in group chat and private messaging
  - Check in/out
  - View dorm rules and announcements
  - Submit appeals when blocked
- **Cannot:**
  - Access admin features
  - View other tenants' data
  - Create announcements or rules

### Landlord
- **Can:**
  - All tenant permissions
  - View tenant management table with room status
  - Approve/decline maintenance requests
  - Print service receipts and reports
  - Issue warnings to tenants
  - Block/unblock tenant accounts
  - Review appeals
  - Create/edit/delete dorm rules
  - Post announcements
  - Create other landlord accounts
  - View all tenant profiles
  - Manage emergency reports
  - Private message with tenants
- **Cannot:**
  - Be blocked (landlords exempt from warning system)

---

## Core Modules

### 1. Accounts App
**Purpose:** User management, authentication, profiles

**Models:**
- `User` (extends AbstractUser)
  - Fields: username, email, role, profile_picture, room_number, contact_number, is_blocked, blocked_at, blocked_reason, is_checked_in, checked_in_at, checked_out_at

**Key Views:**
- `register()` - Tenant registration
- `login_view()` - User authentication with emergency alerts
- `profile()` - View/edit user profile
- `check_in()` / `check_out()` - Tenant check-in/out
- `view_tenants()` - Landlord tenant management table
- `create_landlord()` - Landlord account creation (landlord-only)
- `blocked_tenant()` - Blocked user page

**Middleware:**
- `BlockedTenantMiddleware` - Redirects blocked tenants to blocked page

---

### 2. Maintenance App
**Purpose:** Service request management and printable receipts

**Models:**
- `MaintenanceRequest`
  - Fields: title, description, tenant, landlord, status, request_type, room_number, available_date, decline_reason, response_message, response_date

**Key Views:**
- `create_request()` - Submit new request
- `my_requests()` - View tenant's requests
- `manage_requests()` - Landlord request management
- `approve_request()` - Approve a request
- `decline_request()` - Decline with reason
- `edit_request()` - Edit pending request
- `preview_request()` - View request details (modal)
- `print_receipt()` - Generate printable service receipt

**Statuses:**
- `pending` - Awaiting landlord review
- `accepted` - Approved by landlord (receipt available)
- `declined` - Rejected by landlord

**Printable Receipt Features:**
- Official receipt format with FixHub branding
- Receipt ID, service details, tenant info
- Approval information and dates
- Auto-print dialog on load
- Print-friendly CSS styling

---

### 3. Tenant Warnings App
**Purpose:** Warning system, blocking, appeals

**Models:**
- `Warning`
  - Fields: tenant, issued_by, warning_type, title, description, severity, issued_at
- `Appeal`
  - Fields: tenant, reason, additional_info, status, reviewed_by, review_notes, submitted_at, reviewed_at

**Key Views:**
- `issue_warning()` - Landlord issues warning
- `tenant_warnings()` - View tenant's warning history
- `my_warnings()` - Tenant views their warnings
- `blocked_tenants()` - Landlord manages blocked tenants
- `manual_block_tenant()` - Manually block a tenant
- `unblock_tenant()` - Unblock a tenant
- `submit_appeal()` - Tenant submits appeal
- `manage_appeals()` - Landlord reviews appeals
- `review_appeal()` - Approve/reject appeal

**Auto-blocking:**
- Tenant is automatically blocked at 3 warnings
- Blocked tenants cannot access features except logout and appeal

---

### 4. Reports App
**Purpose:** Tenant-landlord communication, negotiations, and printable reports

**Models:**
- `Report`
  - Fields: tenant, landlord, title, description, status, counter_offer, counter_offer_accepted, counter_offer_declined, decline_reason

**Key Views:**
- `create_report()` - Submit report
- `report_list()` - View all reports
- `report_detail()` - View report with negotiation
- `print_report()` - Generate printable communication report
- `submit_counter_offer()` - Landlord counter-offer
- `accept_counter_offer()` - Tenant accepts
- `decline_counter_offer()` - Tenant declines

**Printable Report Features:**
- Formal report layout with FixHub branding
- Complete negotiation history
- Counter-offer status and details
- Auto-print functionality

---

### 5. Private Chat App
**Purpose:** Private messaging between users

**Models:**
- `Conversation`
  - Fields: participants (ManyToMany), created_at, updated_at
- `PrivateMessage`
  - Fields: conversation, sender, content, timestamp, is_read

**Key Views:**
- `inbox()` - View all conversations
- `start_conversation()` - Start chat with user
- `conversation_detail()` - Chat interface
- `get_unread_count()` - API for unread badge

**Features:**
- WhatsApp-style chat interface
- Unread message badges
- Real-time unread count updates
- Direct messaging from tenant profiles

---

### 6. Announcements App
**Purpose:** Landlord-to-tenant announcements

**Models:**
- `Announcement`
  - Fields: title, content, created_by, created_at, is_active

**Key Views:**
- `create()` - Landlord creates announcement
- `list()` - View all announcements
- `detail()` - View single announcement

---

### 7. Dorm Rules App
**Purpose:** Dorm rule management

**Models:**
- `DormRule`
  - Fields: title, description, created_by, created_at, updated_at

**Key Views:**
- `rule_list()` - View all rules
- `rule_create()` - Landlord creates rule
- `rule_edit()` - Landlord edits rule
- `rule_delete()` - Landlord deletes rule

---

### 8. Emergency App
**Purpose:** Emergency alerts and login notifications

**Models:**
- `EmergencyReport`
  - Fields: reported_by, title, description, status, reported_at

**Key Views:**
- `create()` - Report emergency
- `list()` - View all emergencies
- `detail()` - View emergency details

**Login Integration:**
- Active emergencies displayed on login page
- Alert badges and dismissible notifications

---

### 9. Chat App
**Purpose:** Real-time group communication

**Models:**
- `ChatRoom`
  - Fields: name
- `Message`
  - Fields: room, user, content, timestamp

**Key Views:**
- `group_chat()` - Group chat for all users

---

## Database Schema

### Core Tables
1. **accounts_user** - User accounts (Tenant/Landlord)
2. **maintenance_maintenancerequest** - Service requests
3. **tenant_warnings_warning** - Warning records
4. **tenant_warnings_appeal** - Appeal submissions
5. **reports_report** - Reports and negotiations
6. **announcements_announcement** - Announcements
7. **dorm_rules_dormrule** - Dorm rules
8. **emergency_emergencyreport** - Emergency alerts
9. **chat_chatroom** - Chat rooms
10. **chat_message** - Chat messages
11. **private_chat_conversation** - Private conversations
12. **private_chat_privatemessage** - Private messages

### Key Relationships
- User ➔ MaintenanceRequest (one-to-many)
- User ➔ Warning (one-to-many)
- User ➔ Appeal (one-to-many)
- User ➔ Report (one-to-many)
- User ➔ Message (one-to-many)
- User ➔ Conversation (many-to-many)

---

## Security

### Authentication & Authorization
- Django's built-in authentication system
- Role-based access control (tenant vs landlord)
- Login required decorators on all sensitive views

### CSRF Protection
- All POST forms include `{% csrf_token %}`
- CSRF middleware enabled

### Blocked User Protection
- Custom middleware prevents blocked tenants from accessing features
- Blocked users redirected to blocked info page
- Cannot bypass via browser back button

### Password Security
- Passwords hashed with Django's PBKDF2 algorithm
- Password validation on registration

### Data Validation
- Form validation on all user inputs
- ORM-level constraints

---

## API Endpoints

### Authentication
- `GET /login/` - Login page (with emergency alerts)
- `POST /login/` - Authenticate user
- `GET /register/` - Registration page
- `POST /register/` - Create tenant account
- `POST /logout/` - Logout user

### Accounts
- `GET /profile/` - View/edit profile
- `POST /check-in/` - Check in
- `POST /check-out/` - Check out
- `GET /profile/<user_id>/` - View other user profile
- `GET /tenants/` - View tenant management table (landlord)
- `GET /create-landlord/` - Create landlord (landlord-only)
- `GET /blocked/` - Blocked user page

### Maintenance
- `GET /maintenance/my-requests/` - View my requests
- `POST /maintenance/create-request/` - Submit request
- `GET /maintenance/manage-requests/` - Manage requests (landlord)
- `POST /maintenance/manage-requests/<id>/approve/` - Approve request
- `POST /maintenance/manage-requests/<id>/decline/` - Decline request
- `GET /maintenance/my-requests/<id>/edit/` - Edit request
- `GET /maintenance/receipt/<id>/print/` - Print service receipt

### Warnings
- `GET /warnings/tenant/<id>/` - View tenant warnings
- `POST /warnings/issue/<id>/` - Issue warning
- `GET /warnings/my-warnings/` - View my warnings
- `GET /warnings/blocked-tenants/` - View blocked tenants
- `POST /warnings/manual-block/<id>/` - Block tenant
- `POST /warnings/unblock/<id>/` - Unblock tenant
- `POST /warnings/submit-appeal/` - Submit appeal
- `GET /warnings/appeals/` - Manage appeals
- `POST /warnings/appeals/<id>/review/` - Review appeal

### Reports
- `GET /reports/` - View reports
- `POST /reports/create/` - Create report
- `GET /reports/<id>/` - View report detail
- `GET /reports/<id>/print/` - Print communication report

### Private Chat
- `GET /private-chat/inbox/` - View inbox
- `GET /private-chat/start/<user_id>/` - Start conversation
- `GET /private-chat/conversation/<id>/` - Chat interface
- `GET /private-chat/api/unread-count/` - Get unread count

### Dorm Rules
- `GET /dorm-rules/` - View all rules
- `POST /dorm-rules/add/` - Create rule (landlord)
- `POST /dorm-rules/<id>/edit/` - Edit rule (landlord)
- `POST /dorm-rules/<id>/delete/` - Delete rule (landlord)

### Announcements
- `GET /announcements/` - View announcements
- `POST /announcements/create/` - Create announcement (landlord)

### Chat
- `GET /chat/group/` - Group chat
- `POST /chat/group/` - Send message

### Emergency
- `GET /emergency/` - View emergencies
- `POST /emergency/create/` - Report emergency

---

## File Structure

```
tenant revision/
├── accounts/              # User management & tenant table
├── announcements/         # Announcements
├── chat/                  # Group chat
├── dorm_rules/            # Dorm rules
├── dormitory_system/      # Project settings
├── emergency/             # Emergency alerts
├── maintenance/           # Service requests & receipts
├── private_chat/          # Private messaging
├── reports/               # Reports & negotiations
├── tenant_warnings/       # Warnings & appeals
├── templates/             # HTML templates
│   ├── base.html
│   ├── accounts/
│   │   ├── tenant_list.html
│   │   └── ...
│   ├── maintenance/
│   │   ├── receipt_print.html
│   │   └── ...
│   ├── private_chat/
│   │   ├── inbox.html
│   │   ├── conversation_detail.html
│   │   └── ...
│   ├── reports/
│   │   ├── report_print.html
│   │   └── ...
│   └── ...
├── static/                # CSS, JS, images
├── media/                 # User uploads
├── db.sqlite3             # Database
├── manage.py              # Django CLI
├── requirements.txt       # Dependencies
└── README.md              # This file
```

---

## Future Enhancements

- [ ] Email notifications
- [ ] SMS alerts for emergencies
- [ ] Payment integration for rent
- [ ] Visitor management
- [ ] Maintenance staff role
- [ ] Report analytics dashboard
- [ ] Mobile app (React Native/Flutter)
- [ ] Multi-language support
- [ ] PostgreSQL migration for production
- [ ] Docker containerization
- [ ] CI/CD pipeline
- [ ] QR codes on printed receipts
- [ ] Digital signatures for approvals

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License.

---

## Contact

**Project Maintainer:** FixHub Development Team  
**Email:** support@fixhub.com  
**GitHub:** [fixhub-repo](https://github.com/fixhub)

---

## Acknowledgments

- Django Framework
- Bootstrap Team
- Font Awesome
- All contributors and testers

---

**Last Updated:** November 4, 2025

