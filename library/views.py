from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Author, Book
from .forms import AuthorForm, BookForm


# ---------- Home ----------
# Public: anyone can see the dashboard.
def home(request):
    return render(request, 'library/home.html', {
        'author_count': Author.objects.count(),
        'book_count': Book.objects.count(),
        'in_stock_count': Book.objects.filter(in_stock=True).count(),
    })


# ==========================================================
#  BOOK CRUD
#  Reading (list/detail) is public.
#  Writing (add/edit/delete) requires a login.
# ==========================================================
def book_list(request):
    books = Book.objects.select_related('author').all()
    return render(request, 'library/book_list.html', {'books': books})


def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related('author'), pk=pk)
    return render(request, 'library/book_detail.html', {'book': book})


@login_required
def book_add(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'Added “{book.title}”.')
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'library/book_form.html', {'form': form, 'mode': 'add'})


@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book updated.')
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, 'library/book_form.html', {'form': form, 'mode': 'edit', 'book': book})


@login_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'Deleted “{title}”.')
        return redirect('book_list')
    return redirect('book_detail', pk=pk)


# ==========================================================
#  AUTHOR CRUD
# ==========================================================
def author_list(request):
    authors = Author.objects.all()
    return render(request, 'library/author_list.html', {'authors': authors})


def author_detail(request, pk):
    author = get_object_or_404(Author, pk=pk)
    books = author.books.all()
    return render(request, 'library/author_detail.html', {'author': author, 'books': books})


@login_required
def author_add(request):
    if request.method == 'POST':
        form = AuthorForm(request.POST)
        if form.is_valid():
            author = form.save()
            messages.success(request, f'Added {author.name}.')
            return redirect('author_list')
    else:
        form = AuthorForm()
    return render(request, 'library/author_form.html', {'form': form, 'mode': 'add'})


@login_required
def author_update(request, pk):
    author = get_object_or_404(Author, pk=pk)
    if request.method == 'POST':
        form = AuthorForm(request.POST, instance=author)
        if form.is_valid():
            form.save()
            messages.success(request, 'Author updated.')
            return redirect('author_detail', pk=author.pk)
    else:
        form = AuthorForm(instance=author)
    return render(request, 'library/author_form.html', {'form': form, 'mode': 'edit', 'author': author})


@login_required
def author_delete(request, pk):
    author = get_object_or_404(Author, pk=pk)
    if request.method == 'POST':
        name = author.name
        author.delete()
        messages.success(request, f'Deleted {name} and their books.')
        return redirect('author_list')
    return redirect('author_detail', pk=pk)
