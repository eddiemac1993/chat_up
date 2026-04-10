from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, Count
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .forms import SignUpForm, ProfileForm, MessageForm
from .models import Profile, ChatMessage


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = SignUpForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        # Create profile automatically if not handled by signals
        if not hasattr(user, 'profile'):
            Profile.objects.create(user=user)
        login(request, user)
        return redirect("edit_profile")

    return render(request, "chat_up/signup.html", {"form": form})


@login_required
def home_view(request):
    profile = request.user.profile
    # Set user as online
    profile.is_online = True
    profile.last_seen = timezone.now()
    profile.save()

    # Get filter parameters from URL
    tab = request.GET.get('tab', 'discovery')  # discovery, nearby, interests
    query = request.GET.get('q', '')

    my_interests = profile.interests.all()
    
    # Base queryset: exclude self
    users_queryset = Profile.objects.exclude(user=request.user)

    # 1. Apply Tab Filtering
    if tab == 'nearby' and profile.location_area:
        # Filter by people in the same area
        users_queryset = users_queryset.filter(location_area__iexact=profile.location_area)
    
    elif tab == 'interests':
        # Rank by shared interests
        users_queryset = users_queryset.annotate(
            shared_interests_count=Count("interests", filter=Q(interests__in=my_interests))
        ).order_by("-shared_interests_count")

    # 2. Apply Search Query (Search vibes, topics, or area names)
    if query:
        users_queryset = users_queryset.filter(
            Q(vibe__icontains=query) | 
            Q(topic__icontains=query) | 
            Q(location_area__icontains=query) |
            Q(interests__name__icontains=query)
        ).distinct()

    # 3. Handle Anonymous logic for the list view
    # We pass the queryset to the template where we will check user.profile.is_anonymous
    # to display "Anonymous User" instead of their real username.

    return render(request, "chat_up/home.html", {
        "profiles": users_queryset,
        "active_tab": tab,
        "search_query": query,
        "my_profile": profile
    })


@login_required
def edit_profile_view(request):
    form = ProfileForm(request.POST or None, instance=request.user.profile)

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("home")

    return render(request, "chat_up/edit_profile.html", {"form": form})


@login_required
def chat_view(request, username):
    # Find the other user
    other_user = get_object_or_404(User, username=username)

    if other_user == request.user:
        return redirect("home")

    # Retrieve chat history
    messages = ChatMessage.objects.filter(
        Q(sender=request.user, receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    ).order_by("timestamp")

    form = MessageForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        message = form.save(commit=False)
        message.sender = request.user
        message.receiver = other_user
        message.save()
        return redirect("chat", username=other_user.username)

    # Context for template
    # If other_user.profile.is_anonymous is True, the template should use 
    # a placeholder name like "Anonymous User" for the UI.
    return render(request, "chat_up/chat.html", {
        "other_user": other_user,
        "other_profile": other_user.profile,
        "messages": messages,
        "form": form,
    })


@login_required
def logout_view(request):
    # Set user as offline before logging out
    if hasattr(request.user, 'profile'):
        profile = request.user.profile
        profile.is_online = False
        profile.last_seen = timezone.now()
        profile.save()
    
    from django.contrib.auth import logout
    logout(request)
    return redirect("login")