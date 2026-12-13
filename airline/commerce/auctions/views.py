from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.db.models import Max
from decimal import Decimal,InvalidOperation

from .models import User, Listing, Watchlist, Bid, Comment


def index(request):
    listing = Listing.objects.filter(is_active=True)

    categories = Listing.objects.values_list("category", flat=True).distinct()

    return render(request, "auctions/index.html", {
        "listings": listing,
        "categories":categories
    })

@login_required
def create_listing(request):
    if request.method == "POST":
        title = request.POST["title"]
        description = request.POST["description"]

        try:
            starting_bid = Decimal(request.POST["starting_bid"])
        except(InvalidOperation, TypeError):
            return render(request, "auctions/create_listing.htnl", {
                "message": "Starting bid must be greater than zero"
            })
        if starting_bid <= 0:
            return render(request, "auctions/create_listing.htnl", {
                "message": "Starting bid must be greater than zero"
            })


        image_url = request.POST["image_url"]
        category = request.POST["category"]
        listing = Listing(
            title = title,
            description = description,
            starting_bid = starting_bid,
            image_url = image_url,
            category = category,
            owner = request.user
        )
        listing.save()
        return HttpResponseRedirect(reverse("index"))
    return render(request, "auctions/create_listing.html")

def listing(request, listing_id):
    listing = Listing.objects.get(id=listing_id)

    highest_bid = Bid.objects.filter(
        listing = listing
    ).aggregate(Max("amount")) ["amount__max"]

    if highest_bid is None:
        highest_bid = listing.starting_bid
    winner = None
    if not listing.is_active:
            winner = Bid.objects.filter(
                listing=listing,
                amount=highest_bid
            ).first()

    return render(request, "auctions/listing.html", {
        "listing": listing,
        "highest_bid": highest_bid,
        "winner":winner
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
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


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
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")

@login_required
def add_watchlist(request, listing_id):
    listing = Listing.objects.get(id=listing_id)
    Watchlist.objects.get_or_create(
        user = request.user,
        listing = listing
    )
    return HttpResponseRedirect(reverse("listing", args=[listing_id]))

@login_required
def watchlist_view(request):
    watchlist_items = Watchlist.objects.filter(user=request.user)

    return render(request, "auctions/watchlist.html", {
        "watchlist_items": watchlist_items
    })

@login_required
def remove_watchlist(request, listing_id):
    Watchlist.objects.filter(
        user = request.user,
        listing_id = listing_id
    ).delete()

    return HttpResponseRedirect(reverse("watchlist"))

@login_required
def add_bid(request, listing_id):
   listing = Listing.objects.get(id=listing_id)

   if not listing.is_active or request.user == listing.owner:
       return HttpResponseRedirect(reverse("listing", args=[listing_id]))

   if request.method != "POST":
       return HttpResponseRedirect(reverse("listing", args=[listing_id]))

   amount = request.POST["bid"]

   try:
       amount = Decimal(amount)
   except InvalidOperation:
       return HttpResponseRedirect(reverse("listing", args=[listing_id]))

   highest_bid = Bid.objects.filter(
           listing=listing
       ).aggregate(Max("amount")) ["amount__max"]

   if highest_bid is None:
           highest_bid = listing.starting_bid

   if amount > highest_bid:
           Bid.objects.create(
               listing=listing,
               bidder=request.user,
               amount=amount
           )
   return HttpResponseRedirect(reverse("listing", args=[listing_id]))

@login_required
def close_auction(request, listing_id):
   listing = Listing.objects.get(id=listing_id)

   if request.method == "POST" and request.user == listing.owner and listing.is_active:
       listing.is_active = False
       listing.save()

   return HttpResponseRedirect(reverse("listing", args=[listing_id]))

@login_required
def add_comment(request, listing_id):
   listing = Listing.objects.get(id=listing_id)

   if request.method != "POST":
       return HttpResponseRedirect(reverse("listing", args=[listing_id]))
   
   content = request.POST["content"].strip()


   if not content:
       return HttpResponseRedirect(reverse("listing", args=[listing_id]))

   Comment.objects.create(
           listing=listing,
           author =request.user,
           content=content
       )
   return HttpResponseRedirect(reverse("listing", args=[listing_id]))

def category(request, category):
    listings = Listing.objects.filter(
        category=category,
        is_active=True
    )
    return render(request, "auctions/category.html", {
        "listings": listings,
        "category": category
    })