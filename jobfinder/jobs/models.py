from django.db import models

class Job(models.Model):
    title = models.CharField(max_length=255)
    recruiter = models.ForeignKey('accounts.Recruiter', on_delete=models.CASCADE)
    description = models.TextField()
    
    def __str__(self):
        return self.title
