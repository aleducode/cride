import factory

from cride.users.models import Profile
from cride.users.models import User


class ProfileFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Profile


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    username = factory.Sequence("user{}".format)
    email = factory.LazyAttribute("{0.username}@example.com".format)
    first_name = "Ana"
    last_name = "Ruiz"
    phone_number = "+525512345678"
    is_verified = True
    password = factory.django.Password("carpool-2027")
    profile = factory.RelatedFactory(ProfileFactory, factory_related_name="user")
