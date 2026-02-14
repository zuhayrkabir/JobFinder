from django.db import models

class Application(models.Model):
    class ApplicationStatus(models.TextChoices): # enum for application status
        APPLIED = 'AP', 'Applied'
        UNDER_REVIEW = 'UR', 'Under Review'
        INTERVIEW = 'IN', 'Interview'
        OFFER = 'OF', 'Offer'
        CLOSED = 'CL', 'Closed'

    applicant = models.ForeignKey('accounts.JobSeeker', on_delete=models.CASCADE)
    job = models.ForeignKey('jobs.Job', on_delete=models.CASCADE)
    status = models.CharField(max_length=2, choices=ApplicationStatus.choices, default=ApplicationStatus.APPLIED)
    applied_time = models.DateTimeField(auto_now_add=True)
    # cover_letter = models.TextField(blank=True)
    # resume = models.FileField(upload_to='resumes/', blank=True)

    def __str__(self):
        return f"{self.applicant.user} - {self.job}"
