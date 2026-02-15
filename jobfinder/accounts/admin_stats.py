import csv

from django.contrib.auth import get_user_model
from django.http import HttpResponse

from accounts.models import JobSeeker, Recruiter
from applications.models import Application
from jobs.models import Job


def export_buzzboard_stats_csv(request):
    """
    Admin-only view (wrap with admin.site.admin_view) that downloads site stats as CSV.
    Output is 2 columns and 10 rows (including blank spacer rows).
    """
    User = get_user_model()

    users_count = User.objects.count()

    jobseekers_count = JobSeeker.objects.count()
    jobseekers_complete_count = (
        JobSeeker.objects.exclude(headline="")
        .exclude(skills="")
        .exclude(location="")
        .exclude(links={})
        .count()
    )
    jobseekers_complete_pct = (
        (jobseekers_complete_count / jobseekers_count) * 100.0 if jobseekers_count else 0.0
    )

    recruiters_count = Recruiter.objects.count()
    recruiters_complete_count = (
        Recruiter.objects.exclude(company_name="")
        .exclude(user__first_name="")
        .exclude(user__last_name="")
        .count()
    )
    recruiters_complete_pct = (
        (recruiters_complete_count / recruiters_count) * 100.0 if recruiters_count else 0.0
    )

    jobs_count = Job.objects.count()
    applications_count = Application.objects.count()

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="buzzboard_stats.csv"'

    writer = csv.writer(response)
    writer.writerow(["Number of Users", users_count])
    writer.writerow(["", ""])
    writer.writerow(["Number of Job Seekers", jobseekers_count])
    writer.writerow(["Job Seekers with Complete Profiles (%)", f"{jobseekers_complete_pct:.1f}%"])
    writer.writerow(["", ""])
    writer.writerow(["Number of Recruiters", recruiters_count])
    writer.writerow(["Recruiters with Complete Profiles (%)", f"{recruiters_complete_pct:.1f}%"])
    writer.writerow(["", ""])
    writer.writerow(["Number of Job Postings", jobs_count])
    writer.writerow(["Number of Applications", applications_count])

    return response

