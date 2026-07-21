from django import forms
from .models import Author, Book


class AuthorForm(forms.ModelForm):
    class Meta:
        model = Author
        fields = ['name', 'email', 'country', 'bio']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Ursula K. Le Guin'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'author@example.com'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. United States'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'A short biography...'}),
        }


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'isbn', 'author', 'genre', 'published_year', 'price', 'in_stock']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. The Left Hand of Darkness'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '13-digit ISBN'}),
            'author': forms.Select(attrs={'class': 'form-control'}),
            'genre': forms.Select(attrs={'class': 'form-control'}),
            'published_year': forms.NumberInput(attrs={'class': 'form-control', 'min': 1000, 'max': 2100}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': 0}),
            'in_stock': forms.CheckboxInput(attrs={'class': 'form-check'}),
        }
        help_texts = {
            'isbn': '13 digits, no dashes.',
        }

    def clean_isbn(self):
        isbn = self.cleaned_data['isbn'].replace('-', '').strip()
        if not isbn.isdigit() or len(isbn) != 13:
            raise forms.ValidationError('ISBN must be exactly 13 digits.')
        return isbn

    def clean_published_year(self):
        year = self.cleaned_data['published_year']
        if year < 1000 or year > 2100:
            raise forms.ValidationError('Enter a valid publication year.')
        return year
