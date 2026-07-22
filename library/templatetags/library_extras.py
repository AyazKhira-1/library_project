"""
Custom template filters.

Django templates can call methods with NO arguments ({{ book.can_edit }} would
call can_edit() with nothing), but can't pass arguments. A filter is how you
pass one: {% if book|editable_by:user %}
"""
from django import template

register = template.Library()


@register.filter
def editable_by(book, user):
    """{% if book|editable_by:user %} — owner or librarian?"""
    return book.can_edit(user)


@register.filter
def owned_by(book, user):
    """{% if book|owned_by:user %} — did this user add it?"""
    return book.is_owned_by(user)
