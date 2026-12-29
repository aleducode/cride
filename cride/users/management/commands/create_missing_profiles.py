"""Backfill profiles for users created before sign up started creating them."""

from django.core.management.base import BaseCommand

from cride.users.models import Profile
from cride.users.models import User


class Command(BaseCommand):
    help = "Create the profile of every user that lacks one."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Only report the count.",
        )

    def handle(self, *args, **options):
        user_ids = list(User.objects.filter(profile=None).values_list("pk", flat=True))
        if not options["dry_run"]:
            Profile.objects.bulk_create(
                [Profile(user_id=user_id) for user_id in user_ids],
                batch_size=1000,
                ignore_conflicts=True,
            )
        verb = "Would create" if options["dry_run"] else "Created"
        self.stdout.write(f"{verb} {len(user_ids)} profiles")
