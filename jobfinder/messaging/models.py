from django.conf import settings
from django.db import models
from django.utils import timezone

User = settings.AUTH_USER_MODEL


class Thread(models.Model):
    user1 = models.ForeignKey(User, related_name="thread_user1", on_delete=models.CASCADE)
    user2 = models.ForeignKey(User, related_name="thread_user2", on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user1", "user2"], name="unique_thread_pair"),
        ]

    def __str__(self):
        return f"Thread({self.user1}, {self.user2})"

    def other_user(self, me):
        return self.user2 if me == self.user1 else self.user1

    def touch(self):
        self.updated_at = timezone.now()
        self.save(update_fields=["updated_at"])

    @staticmethod
    def normalize_pair(a, b):
        """
        Ensure consistent ordering so (A,B) and (B,A) don't become different threads.
        """
        return (a, b) if a.id < b.id else (b, a)


class Message(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="messaging_messages")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.thread.updated_at = timezone.now()
        self.thread.save()


    def touch(self):
        self.save(update_fields=["updated_at"])



