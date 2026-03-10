from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager

class UserManager(BaseUserManager):
    def create_user(self, email, username=None, password=None, **extra_fields):
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, username, password, **extra_fields)

class CustomUser(AbstractUser):
    username = models.CharField(max_length=150, unique=True, blank=True, null=True)
    email = models.EmailField(unique=True)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    objects = UserManager()

class JobSeeker(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="seeker_profile"
    )    
    headline = models.CharField(max_length=255, blank=True)
    skills = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    latitude = models.FloatField(default=0.0,null=True, blank=True)
    longitude = models.FloatField(default=0.0,null=True, blank=True)

    @property
    def is_profile_complete(self):
        return self.headline and self.skills and self.location and self.links

    def __str__(self):
        return self.user.email
    
    @property
    def is_profile_complete(self):
        return self.headline and self.skills and self.location and self.links

    def __str__(self):
        return self.user.email

class Seeker(CustomUser):
    class Meta:
        proxy = True
        verbose_name = 'Job Seeker'
        verbose_name_plural = 'Job Seekers'


#Job Seeker profile sub-categories
class Experience(models.Model):
    seeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE, related_name='experiences')
    company = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    description = models.TextField()

class Education(models.Model):
    seeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE, related_name='education')
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=200)
    graduation_year = models.IntegerField()

class Project(models.Model):
    seeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=200)
    description = models.TextField()
    url = models.URLField(blank=True)

class Link(models.Model):
    seeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE, related_name='links')
    site = models.CharField(max_length=30)
    url = models.URLField(blank=True)


class Recruiter(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recruiter_profile')
    company_name = models.CharField(max_length=255)
    company_website = models.URLField(blank=True)
    company_bio = models.TextField(blank=True)

    @property
    def is_profile_complete(self):
        # TODO: check first and last names?
        return self.company_name and self.company_bio and self.company_website

    def __str__(self):
        return self.user.email

class JobRecruiter(CustomUser):
    class Meta:
        proxy = True
        verbose_name = 'Recruiter'
        verbose_name_plural = 'Recruiters'



User = settings.AUTH_USER_MODEL


class Conversation(models.Model):
    recruiter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recruiter_conversations')
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name='candidate_conversations')
    created_at = models.DateTimeField(auto_now_add=True)

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="account_messages"
    )
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

class CandidateFilter(models.Model):
    recruiter = models.ForeignKey(Recruiter, on_delete=models.CASCADE, related_name="saved_candidate_filters")

    # store the same filter inputs as your GET params
    location = models.CharField(max_length=255, blank=True, default="")
    skill = models.CharField(max_length=255, blank=True, default="")
    project = models.CharField(max_length=255, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Filter for {self.recruiter} ({self.location}, {self.skill}, {self.project})"