from django.db import models
from django.conf import settings


class Author(models.Model):
    """The 'one' side — one author writes many books."""
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)
    country = models.CharField(max_length=60)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def book_count(self):
        return self.books.count()


class Book(models.Model):
    """The 'many' side — each book belongs to exactly one author."""

    GENRE_CHOICES = [
        ('fiction', 'Fiction'),
        ('nonfiction', 'Non-fiction'),
        ('scifi', 'Science Fiction'),
        ('fantasy', 'Fantasy'),
        ('mystery', 'Mystery'),
        ('biography', 'Biography'),
        ('history', 'History'),
        ('poetry', 'Poetry'),
    ]

    title = models.CharField(max_length=200)
    isbn = models.CharField('ISBN', max_length=13, unique=True)
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name='books'
    )
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, default='fiction')
    published_year = models.IntegerField()
    price = models.DecimalField(max_digits=7, decimal_places=2)
    in_stock = models.BooleanField(default=True)

    # --- OWNERSHIP ---
    # Who added this book. Second FK on this model — this one points at User.
    # settings.AUTH_USER_MODEL instead of importing User directly: if you ever
    # swap in a custom user model, this keeps working.
    # null=True because the 14 seeded books already exist with no owner.
    # on_delete=SET_NULL so deleting a user doesn't delete their books —
    # the books stay, they just become unowned.
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='books_added',
    )

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title

    # ----- permission helpers (used by views AND templates) -----
    def is_owned_by(self, user):
        """True if this user added this book."""
        return bool(user.is_authenticated and self.added_by_id == user.id)

    def can_edit(self, user):
        """Librarians edit anything; members edit only what they added."""
        if not user.is_authenticated:
            return False
        if user.is_superuser or user.groups.filter(name='Librarians').exists():
            return True
        return self.is_owned_by(user)
