from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie

import json

from .models import User, Post


def index(request):
    all_posts = Post.objects.all().order_by("-timestamp")
    
    # Paginate: Show 10 posts per page
    paginator = Paginator(all_posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, "network/index.html", {
        "page_obj": page_obj
    })


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")


@login_required
def new_post(request):
    if request.method == "POST":
        content = request.POST.get("content")
        if content:

            Post.objects.create(user=request.user, content=content)
            return redirect("index")
        else:
            return render(request, "network/index.html", {"error": "Post cannot be empty."})

    return render(request, "network/new_post.html")



def profile(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    
    user_posts = Post.objects.filter(user=target_user).order_by("-timestamp")
    
    # Paginate posts (10 per page)
    paginator = Paginator(user_posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Check if the logged-in user is already following this person
    is_following = False
    if request.user.is_authenticated:
        is_following = request.user.following.filter(pk=user_id).exists()

    return render(request, "network/profile.html", {
        "target_user": target_user,
        "page_obj": page_obj,
        "is_following": is_following,
        "follower_count": target_user.followers.count(),
        "following_count": target_user.following.count()
    })



def toggle_like(request, post_id):
    if request.method != "PUT":
        return JsonResponse({"error": "PUT request required."}, status=400)
    
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required."}, status=401)

    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return JsonResponse({"error": "Post not found."}, status=404)

    user_liked = post.likes.filter(id=request.user.id).exists()

    if user_liked:
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True

    return JsonResponse({
        "liked": liked,
        "like_count": post.likes.count()
    })

@login_required
def following(request):
    followed_users = request.user.following.all()
    posts = Post.objects.filter(user__in=followed_users).order_by("-timestamp")
    
    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, "network/following.html", {
        "page_obj": page_obj
    })

def toggle_follow(request, user_id):
    if request.method == "POST" and request.user.is_authenticated:
        target_user = get_object_or_404(User, pk=user_id)
        
        if request.user != target_user:
            if request.user.following.filter(pk=user_id).exists():
                request.user.following.remove(target_user)
            else:
                request.user.following.add(target_user)
    return redirect("profile", user_id=user_id)


def edit_post(request, post_id):
    if request.method != "PUT":
        return JsonResponse({"error": "PUT request required."}, status=400)
    
    post = Post.objects.get(pk=post_id)
    
    # SECURITY: Ensure only the author can edit
    if request.user != post.user:
        return JsonResponse({"error": "Unauthorized"}, status=403)

    # Load the new content from the request body
    data = json.loads(request.body)
    new_content = data.get("content", "").strip()

    if not new_content:
        return JsonResponse({"error": "Content cannot be empty"}, status=400)

    post.content = new_content
    post.save()
    
    return JsonResponse({"message": "Post updated successfully", "content": post.content})

    