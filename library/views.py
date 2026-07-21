from django.shortcuts import render, redirect, get_object_or_404
from .models import Author, Book
from .forms import AuthorForm, BookForm


# ---------- Home ----------
def home(request):
    return render(request, 'library/home.html', {
        'author_count': Author.objects.count(),
        'book_count': Book.objects.count(),
        'in_stock_count': Book.objects.filter(in_stock=True).count(),
    })


# ==========================================================
#  BOOK CRUD
# ==========================================================
def book_list(request):
    # select_related pulls the author in the same query (avoids N+1 queries)
    books = Book.objects.select_related('author').all()
    return render(request, 'library/book_list.html', {'books': books})


def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related('author'), pk=pk)
    return render(request, 'library/book_detail.html', {'book': book})


def book_add(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'library/book_form.html', {'form': form, 'mode': 'add'})


def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, 'library/book_form.html', {'form': form, 'mode': 'edit', 'book': book})


def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        book.delete()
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
    # author.books.all() works because of related_name='books' on the FK
    books = author.books.all()
    return render(request, 'library/author_detail.html', {'author': author, 'books': books})


def author_add(request):
    if request.method == 'POST':
        form = AuthorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('author_list')
    else:
        form = AuthorForm()
    return render(request, 'library/author_form.html', {'form': form, 'mode': 'add'})


def author_update(request, pk):
    author = get_object_or_404(Author, pk=pk)
    if request.method == 'POST':
        form = AuthorForm(request.POST, instance=author)
        if form.is_valid():
            form.save()
            return redirect('author_detail', pk=author.pk)
    else:
        form = AuthorForm(instance=author)
    return render(request, 'library/author_form.html', {'form': form, 'mode': 'edit', 'author': author})


def author_delete(request, pk):
    author = get_object_or_404(Author, pk=pk)
    if request.method == 'POST':
        author.delete()   # CASCADE also deletes this author's books
        return redirect('author_list')
    return redirect('author_detail', pk=pk)
