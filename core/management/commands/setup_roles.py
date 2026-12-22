from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

VIEW, ADD, CHANGE, DELETE = "view", "add", "change", "delete"

# role -> {(app, model): actions}
ROLES = {
    "Recruiter": {
        ("careers", "joblisting"): [VIEW, ADD, CHANGE],
        ("careers", "application"): [VIEW, CHANGE],
        ("accounts", "candidateprofile"): [VIEW],
        ("accounts", "employerprofile"): [VIEW, CHANGE],
        ("enquiries", "employerenquiry"): [VIEW, CHANGE],
    },
    "Counsellor": {
        ("enquiries", "appointment"): [VIEW, CHANGE],
        ("enquiries", "educationenquiry"): [VIEW, CHANGE],
        ("enquiries", "servicerequest"): [VIEW, CHANGE],
    },
    "Enquiry desk": {
        ("enquiries", "contactenquiry"): [VIEW, CHANGE],
        ("enquiries", "partnerenquiry"): [VIEW, CHANGE],
        ("enquiries", "servicerequest"): [VIEW, CHANGE],
        ("enquiries", "datarequest"): [VIEW, CHANGE],
    },
    "Content editor": {
        **{("content", m): [VIEW, ADD, CHANGE, DELETE]
           for m in ["article", "articlecategory", "destination", "faq", "teammember"]},
        ("content", "service"): [VIEW, CHANGE],
        ("content", "page"): [VIEW, CHANGE],
        ("core", "siteimage"): [VIEW, ADD, CHANGE, DELETE],
        ("core", "sitesettings"): [VIEW, CHANGE],
    },
}


class Command(BaseCommand):
    help = "Create or refresh the staff role groups."

    def handle(self, *args, **options):
        for role, grants in ROLES.items():
            group, _ = Group.objects.get_or_create(name=role)
            perms = []
            for (app, model), actions in grants.items():
                for action in actions:
                    perms.append(Permission.objects.get(content_type__app_label=app, codename=f"{action}_{model}"))
            group.permissions.set(perms)
        self.stdout.write(f"Roles ready: {', '.join(ROLES)}")
