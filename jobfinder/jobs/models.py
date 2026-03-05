from django.db import models

class Job(models.Model):
    title = models.CharField(max_length=255)
    recruiter = models.ForeignKey('accounts.Recruiter', on_delete=models.CASCADE)
    # company is referenced through recruiter, so not adding it here
    description = models.TextField()
    skills = models.TextField(blank=True)
    location = models.TextField(blank=True)
    latitude = models.FloatField(blank=True, default=0.0)
    longitude = models.FloatField(blank=True, default=0.0)
    salary = models.IntegerField(default=0)
    remote = models.BooleanField(default=False)
    visa_sponsorship = models.BooleanField(default=False)
    # picture?
    
    def __str__(self):
        return self.title
