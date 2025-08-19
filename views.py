from django.shortcuts import render, redirect
from .forms import KweetForm
from .models import Kweet, Profile

def dashboard(request):
    form = KweetForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            kweet = form.save(commit=False)
            kweet.user = request.user
            kweet.save()
            return redirect("kwitter:dashboard")
        
    followed_kweets = Kweet.objects.filter(
        user__profile__in=request.user.profile.follows.all()
    ).order_by("-created_at")
        
    return render(
        request,
        "kwitter/dashboard.html",
        {"form": form, "kweets": followed_kweets}
    )

def profile_list(request):
    profiles = Profile.objects.exclude(user=request.user)
    return render(request, "kwitter/profile_list.html", {"profiles": profiles})

def profile(request, pk):
    if not hasattr(request.user, 'profile'):
        missing_profile = Profile(user=request.user)
        missing_profile.save()

    profile = Profile.objects.get(pk=pk)
    if request.method == "POST":
        current_user_profile = request.user.profile
        data = request.POST
        action = data.get("follow")
        if action == "follow":
            current_user_profile.follows.add(profile)
        elif action == "unfollow":
            current_user_profile.follows.remove(profile)
        current_user_profile.save()
    return render(request, "kwitter/profile.html", {"profile": profile})
