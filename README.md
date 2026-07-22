# 📚 The Stacks — Django Library Management System

A full-featured library manager built with Django. Two related models, complete CRUD, user authentication, and a two-layer permission system combining **object ownership** with **role-based access control**.

Built as a learning project — every concept is commented in the source.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.0+-092E20?logo=django&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue)

---

## Table of contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Tech stack](#tech-stack)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Project structure](#project-structure)
- [Data model](#data-model)
- [Permissions](#permissions)
- [URL reference](#url-reference)
- [Management commands](#management-commands)
- [Concepts demonstrated](#concepts-demonstrated)
- [Roadmap](#roadmap)
- [License](#license)

---

## Features

**Catalog**
- Full CRUD for **Books** and **Authors**
- One-to-many relationship — an author has many books
- Genre choices, ISBN validation, stock tracking, decimal pricing
- Filter your own contributions with `?mine=1`
- Empty states, inline validation errors, and flash messages throughout

**Accounts**
- Sign up, sign in, sign out (POST-only for safety)
- Profile page with editable name and email
- Password change that keeps you signed in
- Passwords hashed with PBKDF2 — never stored in plain text

**Access control**
- Anonymous visitors can browse the whole catalog
- Members add books and edit **only what they added**
- Librarians edit **any** book and manage authors
- Enforced in views, mirrored in templates, with a custom 403 page

**Interface**
- Server-rendered templates with a shared base layout
- Responsive down to mobile; no JavaScript framework
- Warm "reading room" palette with Fraunces + Inter typography

---

## Screenshots

> Add your own after running locally — drop images in `docs/` and link them here.

| Book list | Book detail | Sign up |
|---|---|---|
| `docs/books.png` | `docs/detail.png` | `docs/signup.png` |

---

## Tech stack

| Layer | Choice |
|---|---|
| Framework | Django 5.0+ (tested on 6.0) |
| Database | SQLite (default) — swap in `DATABASES` for Postgres |
| Templates | Django Template Language |
| Auth | `django.contrib.auth` — built-in `User`, sessions, groups |
| Styling | Hand-written CSS, no build step |
| Fonts | Fraunces (display), Inter (body), JetBrains Mono (data) |

---

## Quick start

### 1. Clone and enter

```bash
git clone https://github.com/AyazKhira-1/library_project.git
cd library_project
```

### 2. Virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install

```bash
pip install -r requirements.txt
```

### 4. Create the Django project shell

This repo ships the **apps** (`library/`, `accounts/`). Generate the project config around them:

```bash
django-admin startproject config .
```

Then apply the settings in [Configuration](#configuration) below.

### 5. Migrate, seed, and run

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py setup_roles                 # creates Librarians + Members groups
python manage.py loaddata seed_data.json     # 6 authors, 14 books
python manage.py createsuperuser             # your admin account
python manage.py runserver
```

Open **http://127.0.0.1:8000/**

> **First login:** your superuser bypasses every permission check. To test the Member experience, sign up a second account through `/accounts/signup/` — new users automatically join the **Members** group.

---

## Configuration

Two edits to the generated `config/` package.

### `config/settings.py`

```python
INSTALLED_APPS = [
    # ... Django defaults ...
    'library',
    'accounts',
]

TEMPLATES = [
    {
        # ...
        'DIRS': [BASE_DIR / 'templates'],          # for 403.html
        'OPTIONS': {
            'context_processors': [
                # ... Django defaults ...
                'library.context_processors.roles',  # exposes is_librarian / is_member
            ],
        },
    },
]

# Auth redirects
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'home'
LOGOUT_REDIRECT_URL = 'login'
```

### `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', include('library.urls')),
]
```

A working copy of both files lives in `config_reference/` if you'd rather diff than type.

---

## Project structure

```
library_project/
├── README.md
├── AUTH_SETUP.md              Authentication walkthrough
├── PERMISSIONS.md             Access control deep dive
├── requirements.txt
├── .gitignore
├── .env.example
│
├── templates/
│   └── 403.html               Custom permission-denied page
│
├── config_reference/          Working settings.py / urls.py to copy from
│
├── library/                   ← catalog app
│   ├── models.py              Author, Book, ownership helpers
│   ├── forms.py               ModelForms with custom validation
│   ├── views.py               CRUD, guarded by decorators
│   ├── urls.py                11 routes
│   ├── permissions.py         Role predicates + decorators
│   ├── context_processors.py  Role flags for every template
│   ├── admin.py               Both models registered
│   ├── templatetags/
│   │   └── library_extras.py  editable_by / owned_by filters
│   ├── management/commands/
│   │   └── setup_roles.py     Creates the two groups
│   ├── fixtures/
│   │   └── seed_data.json     Sample data
│   └── templates/library/
│       ├── base.html          Shared nav, styling, messages
│       ├── home.html
│       ├── book_list.html     book_detail / book_form
│       ├── book_detail.html
│       ├── book_form.html     shared add + edit
│       ├── author_list.html
│       ├── author_detail.html shows the author's books
│       └── author_form.html   shared add + edit
│
└── accounts/                  ← auth app
    ├── forms.py               Signup, login, profile, password change
    ├── views.py               Session handling
    ├── urls.py                5 routes
    └── templates/accounts/
        ├── _field.html        Reusable field renderer
        ├── signup.html
        ├── login.html
        ├── profile.html
        └── password_change.html
```

---

## Data model

```
┌─────────────────────┐         ┌──────────────────────────┐
│       Author        │         │          Book            │
├─────────────────────┤         ├──────────────────────────┤
│ name                │         │ title                    │
│ email      (unique) │ 1     ∞ │ isbn         (unique, 13)│
│ bio                 │─────────│ author       FK → Author │
│ country             │ CASCADE │ genre        (8 choices) │
└─────────────────────┘         │ published_year           │
                                │ price        Decimal     │
┌─────────────────────┐         │ in_stock     Boolean     │
│  User (built-in)    │ 1     ∞ │ added_by     FK → User   │
├─────────────────────┤─────────│                          │
│ username, email,    │SET_NULL └──────────────────────────┘
│ password (hashed)   │
└─────────────────────┘
```

**Two foreign keys on `Book`, deliberately different:**

| FK | `on_delete` | Why |
|---|---|---|
| `author` | `CASCADE` | A book can't exist without its author — delete the author, delete the books |
| `added_by` | `SET_NULL` | A book outlives the account that added it — the book stays, ownership clears |

`related_name` gives you the reverse lookups: `author.books.all()` and `user.books_added.all()`.

---

## Permissions

Two layers stacked on top of each other.

| Role | Browse | Add book | Edit/delete book | Manage authors |
|---|:---:|:---:|:---:|:---:|
| **Anonymous** | ✅ | ❌ | ❌ | ❌ |
| **Member** | ✅ | ✅ | own only | ❌ |
| **Librarian** | ✅ | ✅ | any | ✅ |
| **Superuser** | ✅ | ✅ | any | ✅ |

**Layer 1 — ownership.** `Book.added_by` records who created the row. `Book.can_edit(user)` returns `True` for the owner, any Librarian, or a superuser.

**Layer 2 — roles.** Django's built-in `Group` model. `setup_roles` creates **Librarians** and **Members** and attaches the auto-generated model permissions. New signups join Members automatically; promote to Librarian via `/admin` → Users → Groups.

**Enforcement.** Views are guarded by `@login_required`, `@librarian_required`, and `@can_edit_book_required`. Templates hide buttons the user can't use via the `editable_by` filter and the `is_librarian` context flag.

> Hiding a button is UX. The decorator is security. Typing `/books/5/edit/` directly still returns 403 for a non-owner.

Full details in **[PERMISSIONS.md](PERMISSIONS.md)**.

---

## URL reference

### Catalog

| Method | URL | Name | Access |
|---|---|---|---|
| GET | `/` | `home` | public |
| GET | `/books/` | `book_list` | public |
| GET | `/books/?mine=1` | `book_list` | own books |
| GET | `/books/<pk>/` | `book_detail` | public |
| GET·POST | `/books/add/` | `book_add` | logged in |
| GET·POST | `/books/<pk>/edit/` | `book_update` | owner or librarian |
| POST | `/books/<pk>/delete/` | `book_delete` | owner or librarian |
| GET | `/authors/` | `author_list` | public |
| GET | `/authors/<pk>/` | `author_detail` | public |
| GET·POST | `/authors/add/` | `author_add` | librarian |
| GET·POST | `/authors/<pk>/edit/` | `author_update` | librarian |
| POST | `/authors/<pk>/delete/` | `author_delete` | librarian |

### Accounts

| Method | URL | Name | Access |
|---|---|---|---|
| GET·POST | `/accounts/signup/` | `signup` | anonymous |
| GET·POST | `/accounts/login/` | `login` | anonymous |
| POST | `/accounts/logout/` | `logout` | logged in |
| GET·POST | `/accounts/profile/` | `profile` | logged in |
| GET·POST | `/accounts/profile/password/` | `password_change` | logged in |

Destructive actions are **POST only** — a GET-triggered delete or logout can be fired by a prefetching browser or an `<img>` tag.

---

## Management commands

```bash
# Create the Librarians and Members groups with their permissions
python manage.py setup_roles

# Load sample authors and books
python manage.py loaddata seed_data.json

# Export current data back to a fixture
python manage.py dumpdata library --indent 2 > library/fixtures/seed_data.json
```

---

## Concepts demonstrated

Each of these is commented inline where it appears.

**Models**
- `ForeignKey` with `related_name` for reverse lookups
- Choosing `CASCADE` vs `SET_NULL` per relationship
- `settings.AUTH_USER_MODEL` instead of importing `User` directly
- `choices` for constrained fields; `Meta.ordering` for default sort
- Permission logic as model methods, shared by views and templates

**Forms**
- `ModelForm` with `widgets`, `labels`, and `help_texts`
- `clean_<field>()` for per-field validation
- Extending `UserCreationForm` with extra fields
- `form.save(commit=False)` to set fields the form doesn't expose

**Views**
- The POST-validate-redirect pattern (PRG)
- `get_object_or_404` instead of bare `.get()`
- `select_related()` to avoid N+1 queries
- Custom decorators wrapping `@login_required`
- `django.contrib.messages` for flash feedback

**Templates**
- `{% extends %}` / `{% block %}` inheritance
- `{% include %}` with parameters for repeated fragments
- Custom template filters — the workaround for methods needing arguments
- Context processors for globally available values
- `{% csrf_token %}` on every mutating form

**Auth & security**
- PBKDF2 password hashing, ~1.2M iterations
- Session-based login; `update_session_auth_hash` after a password change
- The `?next=` redirect flow from `@login_required`
- POST-only logout and deletes
- Object-level checks that survive direct URL entry

---

## Roadmap

- [ ] Pagination on the book and author lists
- [ ] Search and genre filtering
- [ ] Cover image uploads (`ImageField`, `MEDIA_ROOT`)
- [ ] Password reset via email
- [ ] Borrowing/checkout with due dates — a third table
- [ ] REST API with Django REST Framework
- [ ] Test suite with `pytest-django`
- [ ] Docker Compose setup with Postgres

---

## License

MIT — see [LICENSE](LICENSE).

---

<div align="center">
Built while learning Django. Issues and PRs welcome.
</div>
