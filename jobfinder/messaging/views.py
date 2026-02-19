from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from accounts.models import JobSeeker
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.utils.dateparse import parse_datetime
from django.conf import settings
from django.core.mail import EmailMessage



from .models import Thread, Message

User = get_user_model()

@login_required
def inbox(request):
    threads = Thread.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).order_by("-created_at")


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
    # all job seekers (exclude yourself)
    jobseekers = (
        User.objects
        .filter(seeker_profile__isnull=False)
        .exclude(id=request.user.id)
        .select_related("seeker_profile")
        .order_by("email")
    )

    # For right-side preview
    selected_user = None
    selected_profile = None
    selected_seeker = None

    # GET param: ?user_id=123
    user_id = request.GET.get("user_id")
    if user_id:
        selected_user = get_object_or_404(
            User.objects.select_related("seeker_profile"),
            id=user_id,
            seeker_profile__isnull=False
        )
        selected_profile = selected_user.seeker_profile

        # load related items for preview
        selected_seeker = (
            JobSeeker.objects
            .prefetch_related("experiences", "education", "projects")
            .get(user=selected_user)
        )

    if request.method == "POST":
        other_user_id = request.POST.get("other_user")
        first_message = request.POST.get("message", "").strip()

        if not other_user_id:
            return render(request, "messaging/start_thread.html", {
                "jobseekers": jobseekers,
                "error": "Please select a user.",
                "selected_user": selected_user,
                "selected_seeker": selected_seeker,
            })

        other = get_object_or_404(User, id=other_user_id, seeker_profile__isnull=False)

        thread = Thread.objects.filter(
            Q(user1=request.user, user2=other) | Q(user1=other, user2=request.user)
        ).first()

        if thread is None:
            thread = Thread.objects.create(user1=request.user, user2=other)

        if first_message:
            Message.objects.create(thread=thread, sender=request.user, content=first_message)
            thread.touch()

        return redirect("messaging:thread_detail", thread_id=thread.id)


    return render(request, "messaging/start_thread.html", {
        "jobseekers": jobseekers,
        "selected_user": selected_user,
        "selected_profile": selected_profile,
        "selected_seeker": selected_seeker,
    })


@login_required
def thread_detail(request, thread_id):
    thread = get_object_or_404(Thread, id=thread_id)

    if request.user not in [thread.user1, thread.user2]:
        return redirect("messaging:inbox")

    messages = Message.objects.filter(thread=thread).order_by("created_at")

    other = thread.user2 if thread.user1 == request.user else thread.user1

    if request.method == "POST":
        body = request.POST.get("body", "").strip()
        if body:
            Message.objects.create(thread=thread, sender=request.user, content=body)
            # if you have updated_at, you can update it; otherwise remove this line
            # thread.touch()
        return redirect("messaging:thread_detail", thread_id=thread.id)

    return render(request, "messaging/thread_detail.html", {
        "thread": thread,
        "messages": messages,
        "other_email": other.email,
    })


@login_required
def compose_email(request):
    # Recruiters only (matches the UX described)
    if not request.user.groups.filter(name="Recruiter").exists():
        return redirect("messaging:inbox")

    user_id = request.GET.get("user_id") or request.POST.get("user_id")
    if not user_id:
        return redirect("messaging:start_thread")

    jobseeker_user = get_object_or_404(User, id=user_id, seeker_profile__isnull=False)

    recruiter_first = (request.user.first_name or "").strip()
    recruiter_last = (request.user.last_name or "").strip()
    recruiter_full_name = (f"{recruiter_first} {recruiter_last}").strip() or request.user.email
    header_prefill = (
        "Do not reply to this email address\n"
        f"From: {recruiter_full_name}\n"
        f"Reply email address: {request.user.email}\n\n"
    )

    if request.method == "POST":
        subject = (request.POST.get("subject") or "").strip()
        message_text = (request.POST.get("message") or "").strip()
        full_body = f"{header_prefill}{message_text}".rstrip() + "\n"

        # Basic validation: subject/body can be empty? Subject required is typical; body can be empty.
        if not subject:
            return render(
                request,
                "messaging/compose_email.html",
                {
                    "to_email": jobseeker_user.email,
                    "user_id": jobseeker_user.id,
                    "subject": subject,
                    "header": header_prefill,
                    "message": message_text,
                    "error": "Subject is required.",
                    "smtp_not_configured": settings.EMAIL_BACKEND.endswith("console.EmailBackend"),
                },
            )

        if settings.EMAIL_BACKEND.endswith("console.EmailBackend"):
            return render(
                request,
                "messaging/compose_email.html",
                {
                    "to_email": jobseeker_user.email,
                    "user_id": jobseeker_user.id,
                    "subject": subject,
                    "header": header_prefill,
                    "message": message_text,
                    "error": "Email is not configured to send yet. Set EMAIL_HOST / EMAIL_HOST_USER / EMAIL_HOST_PASSWORD and restart the server.",
                    "smtp_not_configured": True,
                },
            )

        try:
            msg = EmailMessage(
                subject=subject,
                body=full_body,
                # Gmail SMTP typically requires the From address to match the authenticated account.
                # We use DEFAULT_FROM_EMAIL (SMTP account) and set Reply-To to the recruiter.
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[jobseeker_user.email],
                reply_to=[request.user.email] if request.user.email else None,
            )
            msg.send(fail_silently=False)
        except Exception as e:
            return render(
                request,
                "messaging/compose_email.html",
                {
                    "to_email": jobseeker_user.email,
                    "user_id": jobseeker_user.id,
                    "subject": subject,
                    "header": header_prefill,
                    "message": message_text,
                    "error": f"Failed to send email: {e}",
                    "smtp_not_configured": settings.EMAIL_BACKEND.endswith("console.EmailBackend"),
                },
            )

        return render(
            request,
            "messaging/compose_email.html",
            {
                "to_email": jobseeker_user.email,
                "user_id": jobseeker_user.id,
                "sent": True,
                "smtp_not_configured": False,
                "header": header_prefill,
                "message": "",
            },
        )

    return render(
        request,
        "messaging/compose_email.html",
        {
            "to_email": jobseeker_user.email,
            "user_id": jobseeker_user.id,
            "header": header_prefill,
            "message": "",
            "smtp_not_configured": settings.EMAIL_BACKEND.endswith("console.EmailBackend"),
        },
    )

