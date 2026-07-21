# The Stacks — Django Library Manager

A two-table CRUD app: **Author** (one) → **Book** (many), linked by a ForeignKey.

## What's inside

```
library_project/
├── README.md
└── library/                    ← the Django app
    ├── models.py               Author + Book (FK relationship)
    ├── forms.py                AuthorForm + BookForm (with validation)
    ├── views.py                Full CRUD for both + a home dashboard
    ├── urls.py                 All 11 routes
    ├── admin.py                Both models registered for /admin
    ├── apps.py
    ├── fixtures/
    │   └── seed_data.json      6 authors + 14 books to load
    └── templates/library/
        ├── base.html           Shared nav + all styling
        ├── home.html
        ├── book_list.html      book_detail / book_form
        ├── book_detail.html
        ├── book_form.html      (shared add + edit)
        ├── author_list.html
        ├── author_detail.html  (shows the author's books)
        └── author_form.html    (shared add + edit)
```

## Setup (from scratch)

If you don't already have a project, create one and drop this `library/` app into it:

```bash
django-admin startproject config .
# copy the library/ folder next to manage.py
```

### 1. Register the app — `config/settings.py`
```python
INSTALLED_APPS = [
    # ...
    'library',
]
```

### 2. Wire the URLs — `config/urls.py`
```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('library.urls')),
]
```

### 3. Create the database tables
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Seed the sample data (JSON fixture)
```bash
python manage.py loaddata seed_data.json
```
You should see: `Installed 20 object(s) from 1 fixture(s)`

### 5. Run it
```bash
python manage.py runserver
```
Open http://127.0.0.1:8000/

## The key concept: the ForeignKey

In `models.py`:
```python
author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books')
```

- **`on_delete=models.CASCADE`** — deleting an author deletes their books too.
  (Swap for `models.PROTECT` to block deletion while books exist.)
- **`related_name='books'`** — lets you write `author.books.all()` to get every
  book by that author. That's exactly what the author detail page uses.
- In `views.py`, `Book.objects.select_related('author')` fetches the book AND its
  author in one query instead of one query per row (the "N+1" problem).

## Routes
| URL | Name | What |
|---|---|---|
| `/` | home | dashboard with counts |
| `/books/` | book_list | all books |
| `/books/add/` | book_add | create |
| `/books/<id>/` | book_detail | view one |
| `/books/<id>/edit/` | book_update | edit |
| `/books/<id>/delete/` | book_delete | delete (POST) |
| `/authors/` | author_list | all authors |
| `/authors/add/` | author_add | create |
| `/authors/<id>/` | author_detail | view + their books |
| `/authors/<id>/edit/` | author_update | edit |
| `/authors/<id>/delete/` | author_delete | delete (POST) |
