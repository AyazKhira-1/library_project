from django.contrib import admin
from .models import Author, Book


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'country', 'book_count')
    search_fields = ('name', 'email')


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'genre', 'published_year', 'price', 'in_stock')
    list_filter = ('genre', 'in_stock', 'published_year')
    search_fields = ('title', 'isbn')
    autocomplete_fields = ('author',)
