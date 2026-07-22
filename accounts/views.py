from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import Group

from .forms import SignUpForm, LoginForm, StyledPasswordChangeForm, ProfileForm


def signup_view(request):
    # Already logged in? No reason to see the signup page.
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()        # password gets hashed here

            # Every new signup becomes a Member. Promoting someone to
            # Librarian is a deliberate admin action (via /admin).
            members, _ = Group.objects.get_or_create(name='Members')
            user.groups.add(members)

            login(request, user)      # log them in immediately
            messages.success(request, f'Welcome, {user.username}. Your account is ready.')
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        # AuthenticationForm takes `request` as its first argument.
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            # The form already verified the credentials; grab the user object.
            user = form.get_user()
            login(request, user)          # creates the session
            messages.success(request, f'Signed in as {user.username}.')
            # Honour ?next=/some/page/ so @login_required redirects work.
            return redirect(request.GET.get('next') or 'home')
    else:
        form = LoginForm(request)
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    # POST only. A GET logout can be triggered by an <img> tag or a
    # prefetching browser, logging people out without their consent.
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have been signed out.')
        return redirect('login')
    return redirect('home')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def password_change_view(request):
    if request.method == 'POST':
        form = StyledPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            # Changing a password rotates the session hash, which would log
            # the user out. This keeps them signed in.
            update_session_auth_hash(request, user)
            messages.success(request, 'Password changed.')
            return redirect('profile')
    else:
        form = StyledPasswordChangeForm(user=request.user)
    return render(request, 'accounts/password_change.html', {'form': form})
