from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
import json
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse

from .models import User, Post


def index(request):
    if request.method == "POST":
        if not request.user.is_authenticated:
            return HttpResponseRedirect(reverse("login"))
        content = request.POST["content"].strip()

        if content:
            Post.objects.create(user=request.user,content=content)

        return HttpResponseRedirect(reverse("index"))
    
    posts = Post.objects.all().order_by("-timestamp")
    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    liked_posts = [
            post.id for post in page_obj
            if request.user.is_authenticated and post.likes.filter(id=request.user.id).exists()
    ]
    return render(request, "network/index.html", {
        "page_obj": page_obj,
        "liked_posts": liked_posts
    })

def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(user=profile_user).order_by("-timestamp")
    is_following = request.user.is_authenticated and request.user.following.filter(id=profile_user.id).exists()
    liked_posts = [
        post.id for post in posts
        if request.user.is_authenticated and post.likes.filter(id=request.user.id).exists()
    ]
    followers_count = profile_user.followers.count()
    following_count = profile_user.following.count()
    return render(request, "network/profile.html", {
        "profile_user": profile_user,
        "posts": posts,
        "is_following":is_following,
        "liked_posts": liked_posts,
        "followers_count":followers_count,
        "following_count": following_count
    })

@login_required
def follow(request, username):
    if request.method != "POST":
        return HttpResponse("POST request required.", status=405)
    target_user = get_object_or_404(User, username=username)
    request.user.following.add(target_user)

    return HttpResponseRedirect(reverse("profile", args=[username]))

@login_required
def unfollow(request, username):
    if request.method != "POST":
        return HttpResponse("POST request required.", status=405)
    target_user = get_object_or_404(User, username=username)
    if target_user== request.user:
        return HttpResponse("You annot unfollow yourself.", status=400)
    if target_user == request.user:
        return HttpResponse("You can't follow yourself", status=400)

    request.user.following.remove(target_user)

    return HttpResponseRedirect(reverse("profile", args=[username]))

@login_required
def following(request):
    followed_users = request.user.following.all()
    posts = Post.objects.filter(user__in=followed_users).order_by("-timestamp")
    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "network/following.html", {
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
def edit_post(request, post_id):
    if request.method != "PUT":
        return JsonResponse({"error": "PUT request required."}, status=405)
    
    post = get_object_or_404(Post, id=post_id)

    if post.user != request.user:
        return JsonResponse({"error": "Not allowed."}, status=403)
    
    data = json.loads(request.body)
    content = data.get("content", "").strip()

    if not content:
        return JsonResponse({"error": "Content can't be empty"}, status=400)

    post.content = content
    post.save()

    return JsonResponse({"message": "Post updated susccessfully."})

@login_required
def like_post(request, post_id):
    if request.method != "POST":
        return JsonResponse({"eerror": "POST requestrequired!"}, status=405)
    post = get_object_or_404(Post, id=post_id)
    if request.user in post.likes.all():
            post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return JsonResponse({
        "likes": post.likes.count(),
        "liked": request.user in post.likes.all()
    })