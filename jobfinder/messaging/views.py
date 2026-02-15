from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q

from .models import Thread, Message

User = get_user_model()

@login_required
def inbox(request):
    threads = Thread.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).order_by("-updated_at")

    thread_data = []

    for t in threads:
        if t.user1 == request.user:
            other = t.user2
        else:
            other = t.user1

        thread_data.append({
            "thread": t,
            "other_email": other.email,
            "updated_at": t.updated_at,
        })

    return render(request, "messaging/inbox.html", {
        "threads": thread_data
    })


@login_required
def start_thread(request):
    # Get all job seekers (Group = "JobSeeker")
    jobseekers = User.objects.filter(groups__name="JobSeeker").exclude(id=request.user.id).order_by("email")

    if request.method == "POST":
        other_user_id = request.POST.get("other_user")
        first_message = request.POST.get("message", "").strip()

        if not other_user_id:
            return render(request, "messaging/start_thread.html", {
                "jobseekers": jobseekers,
                "error": "Please select a user."
            })

        other = get_object_or_404(User, id=other_user_id)

        # Find existing thread (either order)
        thread = Thread.objects.filter(
            Q(user1=request.user, user2=other) | Q(user1=other, user2=request.user)
        ).first()

        if thread is None:
            thread = Thread.objects.create(user1=request.user, user2=other)

        # Optional: create first message immediately
        if first_message:
            Message.objects.create(thread=thread, sender=request.user, body=first_message)
            thread.touch()  # if you have updated_at logic (see model note below)

        return redirect("messaging:thread_detail", thread_id=thread.id)

    return render(request, "messaging/start_thread.html", {"jobseekers": jobseekers})


@login_required
def thread_detail(request, thread_id):
    thread = get_object_or_404(Thread, id=thread_id)

    # Simple access control: must be a participant
    if request.user not in [thread.user1, thread.user2]:
        return redirect("messaging:inbox")

    messages = Message.objects.filter(thread=thread).order_by("created_at")

    if request.method == "POST":
        body = request.POST.get("body", "").strip()
        if body:
            Message.objects.create(thread=thread, sender=request.user, body=body)
            thread.touch()
        return redirect("messaging:thread_detail", thread_id=thread.id)

    return render(request, "messaging/thread_detail.html", {"thread": thread, "messages": messages})
