# Access Control — Ownership + Roles

Verified on Django 6.0. Two layers working together.

## The access matrix

| | Books: read | Books: add | Books: edit/delete | Authors: read | Authors: manage |
|---|---|---|---|---|---|
| **Anonymous** | ✅ | ❌ | ❌ | ✅ | ❌ |
| **Member** | ✅ | ✅ | **own only** | ✅ | ❌ |
| **Librarian** | ✅ | ✅ | **any** | ✅ | ✅ |
| **Superuser** | ✅ | ✅ | any | ✅ | ✅ |

## Layer 1 — Ownership (`added_by`)

`Book` gained a second ForeignKey, this one to `User`:

```python
added_by = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,   # delete a user -> books survive, unowned
    null=True, blank=True,       # the 14 seeded books have no owner
    related_name='books_added',
)
```

Why each argument:
- **`settings.AUTH_USER_MODEL`** instead of importing `User` — survives a swap to a custom user model later.
- **`on_delete=SET_NULL`** — deleting a user shouldn't wipe the library's books. Contrast with the `author` FK, which uses `CASCADE` (no author = no book).
- **`null=True`** — this is why `makemigrations` didn't stop and ask you for a default. Existing rows just get `NULL`.

Stamped at creation in the view:
```python
book = form.save(commit=False)   # build it, don't hit the DB yet
book.added_by = request.user     # stamp the owner
book.save()                      # now write it
```

`commit=False` is the key move — it gives you the unsaved object so you can set fields the form doesn't include.

## Layer 2 — Roles (Django Groups)

Groups are built in. `setup_roles` creates two and attaches Django's
auto-generated model permissions:

```bash
python manage.py setup_roles
# Librarians: 8 permissions
# Members:    3 permissions
```

Django auto-creates 4 permissions per model — `add_book`, `change_book`,
`delete_book`, `view_book` — the moment you migrate. You never write them.

New signups auto-join **Members** (in `accounts/views.py`). Promote someone
to Librarian in `/admin` → Users → pick user → Groups.

## Where the rules live

**`library/permissions.py`** — the predicates and decorators:
```python
is_librarian(user)          # superuser OR in Librarians group
@librarian_required         # 403 unless librarian
@can_edit_book_required     # 403 unless owner or librarian
```

**`library/models.py`** — object-level check on the model itself:
```python
def can_edit(self, user):
    if user.is_superuser or user.groups.filter(name='Librarians').exists():
        return True
    return self.is_owned_by(user)
```

Putting it on the model means views AND templates share one definition. Change
the rule once, it changes everywhere.

## Using it in templates

Django templates can't call methods **with arguments**, so `{{ book.can_edit(user) }}`
is impossible. That's what `library/templatetags/library_extras.py` is for:

```django
{% load library_extras %}
{% if book|editable_by:user %}
    <a href="...">Edit</a>
{% endif %}
```

Role flags come from a **context processor** (`library/context_processors.py`),
so they're in every template with no per-view work:

```django
{% if is_librarian %}<a href="{% url 'author_add' %}">Add author</a>{% endif %}
```

## The security point worth internalizing

Hiding a button is **UX**. The decorator is **security**.

A member who types `/books/5/edit/` directly still gets a 403, even though the
Edit link was never rendered for them. Always enforce in the view; hide in the
template only so people don't click things that will fail.

## Setup

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py setup_roles        # ← creates the two groups
python manage.py createsuperuser
python manage.py runserver
```

Register the context processor in `settings.py`:
```python
TEMPLATES = [{
    'DIRS': [BASE_DIR / 'templates'],     # for 403.html
    'OPTIONS': {'context_processors': [
        # ... the defaults ...
        'library.context_processors.roles',
    ]},
}]
```

Note: the custom 403 page only renders when `DEBUG = False`. With `DEBUG = True`
you get Django's yellow debug traceback instead — that's expected.
