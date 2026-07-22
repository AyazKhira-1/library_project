"""
Creates the Librarians and Members groups and attaches Django's
auto-generated model permissions to them.

Run once after migrating:
    python manage.py setup_roles
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

from library.models import Book, Author


class Command(BaseCommand):
    help = 'Create Librarians and Members groups with their permissions'

    def handle(self, *args, **options):
        book_ct = ContentType.objects.get_for_model(Book)
        author_ct = ContentType.objects.get_for_model(Author)

        def perms(ct, *codes):
            return list(Permission.objects.filter(
                content_type=ct, codename__in=[f'{c}_{ct.model}' for c in codes]
            ))

        # Librarians: everything on both models
        librarians, _ = Group.objects.get_or_create(name='Librarians')
        librarians.permissions.set(
            perms(book_ct, 'add', 'change', 'delete', 'view') +
            perms(author_ct, 'add', 'change', 'delete', 'view')
        )

        # Members: add + view books, view authors.
        # Note: 'change_book'/'delete_book' are NOT granted at the model level.
        # Editing your OWN book is object-level and handled by Book.can_edit().
        members, _ = Group.objects.get_or_create(name='Members')
        members.permissions.set(
            perms(book_ct, 'add', 'view') +
            perms(author_ct, 'view')
        )

        self.stdout.write(self.style.SUCCESS(
            f'Librarians: {librarians.permissions.count()} permissions\n'
            f'Members:    {members.permissions.count()} permissions'
        ))
