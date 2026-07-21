from django.db import models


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
    # The ForeignKey — this is the relationship.
    # on_delete=CASCADE means: delete an author -> their books are deleted too.
    # related_name='books' lets us do author.books.all() in templates/views.
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name='books'
    )
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, default='fiction')
    published_year = models.IntegerField()
    price = models.DecimalField(max_digits=7, decimal_places=2)
    in_stock = models.BooleanField(default=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title
