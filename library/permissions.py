"""
Role helpers built on Django's built-in Group system.

Two roles:
  Librarians — full CRUD on books AND authors
  Members    — add books; edit/delete only books they added; read-only authors

Superusers bypass every check (Django convention).
"""
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

LIBRARIANS = 'Librarians'
MEMBERS = 'Members'


# ---------- plain predicates ----------
def is_librarian(user):
    if not user.is_authenticated:
        return False
    return user.is_superuser or user.groups.filter(name=LIBRARIANS).exists()


def is_member(user):
    if not user.is_authenticated:
        return False
    return is_librarian(user) or user.groups.filter(name=MEMBERS).exists()


# ---------- decorators ----------
def librarian_required(view_func):
    """403 unless the user is a Librarian (or superuser)."""
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not is_librarian(request.user):
            raise PermissionDenied(
                'Only librarians can manage authors.'
            )
        return view_func(request, *args, **kwargs)
    return _wrapped


def can_edit_book_required(view_func):
    """
    403 unless the user may edit THIS book.
    Expects the view signature to be (request, pk).
    """
    @wraps(view_func)
    @login_required
    def _wrapped(request, pk, *args, **kwargs):
        from .models import Book
        from django.shortcuts import get_object_or_404
        book = get_object_or_404(Book, pk=pk)
        if not book.can_edit(request.user):
            raise PermissionDenied(
                'You can only edit books you added.'
            )
        return view_func(request, pk, *args, **kwargs)
    return _wrapped
