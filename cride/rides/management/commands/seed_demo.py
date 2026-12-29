"""Create demo data to try the API by hand."""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.core.management.base import CommandError
from django.db import transaction
from django.utils import timezone

from cride.circles import services as circle_services
from cride.circles.models import Circle
from cride.rides import services as ride_services
from cride.users.models import Profile
from cride.users.models import User

CIRCLE_SLUG = "demo2027"
MEMBERS = 8


class Command(BaseCommand):
    help = "Create verified demo users, a circle and upcoming rides."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            required=True,
            help="Password of every demo user.",
        )
        parser.add_argument("--rides", type=int, default=30, help="Rides to create.")
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Roll everything back.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if Circle.objects.filter(slug_name=CIRCLE_SLUG).exists():
            message = "Demo data already exists."
            raise CommandError(message)
        founder = self._create_user("demo_admin", options["password"])
        circle = circle_services.circle_create(
            founder=founder,
            name="Círculo demo",
            slug_name=CIRCLE_SLUG,
            about="Datos de prueba",
        )
        codes = circle_services.invitations_ensure(
            membership=circle.membership_set.get(user=founder),
        )
        members = [
            self._create_user(f"demo_{number}", options["password"])
            for number in range(1, MEMBERS + 1)
        ]
        for member, code in zip(members, codes, strict=False):
            circle_services.circle_join(
                circle=circle,
                user=member,
                invitation_code=code,
            )
        self._create_rides(circle, members, options["rides"])
        if options["dry_run"]:
            transaction.set_rollback(True)
        verb = "Would create" if options["dry_run"] else "Created"
        self.stdout.write(
            f"{verb} circle {CIRCLE_SLUG} with {MEMBERS + 1} users "
            f"and {options['rides']} rides. "
            "Log in as demo_admin@example.com or demo_1@example.com.",
        )

    def _create_user(self, username, password):
        user = User.objects.create_user(
            email=f"{username}@example.com",
            username=username,
            password=password,
            first_name="Demo",
            last_name=username,
            phone_number="+525512345678",
            is_verified=True,
        )
        Profile.objects.create(user=user)
        return user

    def _create_rides(self, circle, members, count):
        now = timezone.now()
        for number in range(count):
            departure = now + timedelta(hours=number + 1)
            ride = ride_services.ride_create(
                circle=circle,
                driver=members[number % MEMBERS],
                available_seats=3,
                departure_location="Ciudad Universitaria",
                departure_date=departure,
                arrival_location="Santa Fe",
                arrival_date=departure + timedelta(minutes=45),
            )
            ride_services.ride_join(
                ride=ride,
                passenger=members[(number + 1) % MEMBERS],
            )
