from django.shortcuts import render, redirect
from django import forms
from . import util
import markdown2
import random

class NewPageForm(forms.Form):
    title = forms.CharField(label="Title")
    content = forms.CharField(
        label="Content",
        widget=forms.Textarea
    )

class EditPageForm(forms.Form):
    content = forms.CharField(label="content", widget=forms.Textarea)


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request, title):
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": "Page not found"
        })
    content = markdown2.markdown(content)
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": content
    })

def search(request):
    query = request.GET.get("q", "").strip()
    if not query:
        return render(request, "encyclopedia/search.html",{
            "entries": []
        })
    if query in util.list_entries():
        return entry(request, query)

    result = [entry for entry in util.list_entries() if query.lower() in entry.lower()]
    return render(request, "encyclopedia/search.html", {
        "entries": result,
    })
def new_page(request):
    form = NewPageForm()
    if request.method == "POST":
        form = NewPageForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            content = form.cleaned_data["content"]
            if util.get_entry(title) is not None:
                return render(request, "encyclopedia/new_page.html", {
                    "form": form,
                    "error": "An entry with this title already exists."
                })
            util.save_entry(title, content)
            return redirect("entry", title=title)
    return render(request, "encyclopedia/new_page.html", {
                "form": form
            })

def edit_page(request, title):
    content = util.get_entry(title)
    if request.method == "POST":
        form = EditPageForm(request.POST)

        if form.is_valid():
            content = form.cleaned_data["content"]
            util.save_entry(title, content)
            return redirect("entry", title=title)
    else:
        form = EditPageForm(initial={
            "content": content
         })    
    return render(request, "encyclopedia/edit_page.html", {
        "form":form,
        "title": title,
    })
     
def random_page(request):
    entries = util.list_entries()
    if not entries:
        return render(request, "encyclopedia/error.html",{
            "message": "No entries available"
        })
    title = random.choice(entries)
    return redirect("entry", title=title)