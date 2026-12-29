import factory

from cride.circles.models import Circle
from cride.circles.models import Invitation
from cride.circles.models import Membership
from cride.users.tests.factories import UserFactory


class CircleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Circle

    name = "Facultad de Ciencias"
    # Digits 1-9 on purpose: the rides URL used to reject them.
    slug_name = factory.Sequence("ciencias-2027-{}".format)
    about = "Estudiantes"


class MembershipFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Membership

    user = factory.SubFactory(UserFactory)
    circle = factory.SubFactory(CircleFactory)


class InvitationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Invitation

    circle = factory.SubFactory(CircleFactory)
    issued_by = factory.SubFactory(UserFactory)
