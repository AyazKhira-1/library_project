"""Makes role flags available in EVERY template without passing them per-view."""
from .permissions import is_librarian, is_member


def roles(request):
    return {
        'is_librarian': is_librarian(request.user),
        'is_member': is_member(request.user),
    }
