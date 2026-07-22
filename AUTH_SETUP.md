# Adding Auth to The Stacks

Everything here is **verified working** on Django 6.0 (30/30 flow tests passing).

## 1. Register the app — `config/settings.py`

```python
INSTALLED_APPS = [
    # ... the django.contrib.* apps stay as they are ...
    'library',
    'accounts',      # ← new
]
```

`django.contrib.auth` and `django.contrib.sessions` are already in the default
list — that's the whole auth engine. You don't add anything for it.

Then add these three lines at the **bottom** of settings.py:

```python
LOGIN_URL = 'login'            # where @login_required sends anonymous users
LOGIN_REDIRECT_URL = 'home'    # where you land after signing in
LOGOUT_REDIRECT_URL = 'login'  # where you land after signing out
```

## 2. Wire the URLs — `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),   # ← new
    path('', include('library.urls')),
]
```

## 3. Migrate and run

```bash
python manage.py migrate        # creates auth_user, django_session tables
python manage.py runserver
```

Create an admin account to browse users at /admin:
```bash
python manage.py createsuperuser
```

## Routes added

| URL | Name | Login needed |
|---|---|---|
| `/accounts/signup/` | signup | no |
| `/accounts/login/` | login | no |
| `/accounts/logout/` | logout | yes (POST only) |
| `/accounts/profile/` | profile | yes |
| `/accounts/profile/password/` | password_change | yes |

## What's protected in the Library

**Public (anyone):** home, book list, book detail, author list, author detail
**Login required:** every add / edit / delete view

Reading is open, writing is gated. Change this by adding or removing the
`@login_required` decorator in `library/views.py`.
