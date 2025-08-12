from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib import messages
from django.http import JsonResponse
from .forms import SignUpForm
from .models import Profile


# 1. Sign up a new user and update their profile (bio + avatar)
def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST, request.FILES)
        if form.is_valid():
            # Save user first
            user = form.save(commit=False)
            user.save()

            # Profile will be created automatically by post_save signal
            profile = user.profile
            profile.bio = form.cleaned_data.get('bio', '')

            # If avatar uploaded, attach it
            if request.FILES.get('avatar'):
                profile.avatar = request.FILES['avatar']
            profile.save()

            # Log the user in immediately
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('profile_detail', pk=profile.pk)
    else:
        form = SignUpForm()
    
    return render(request, 'accounts/signup.html', {'form': form})


# 2. View a single profile
def profile_detail(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    return render(request, 'accounts/profile_detail.html', {'profile': profile})


# 3. List all profiles
def profile_list(request):
    profiles = Profile.objects.select_related('user').all()
    return render(request, 'accounts/profile_list.html', {'profiles': profiles})


# 4. JSON API endpoint for profiles
def profiles_api(request):
    profiles = Profile.objects.select_related('user').all()
    data = [
        {
            'id': p.id,
            'username': p.user.username,
            'bio': p.bio,
            'avatar_url': request.build_absolute_uri(p.avatar.url) if p.avatar else None,
        }
        for p in profiles
    ]
    return JsonResponse(data, safe=False)
