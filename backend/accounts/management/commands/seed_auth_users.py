from django.core.management.base import BaseCommand

from accounts.models import User


class Command(BaseCommand):
    help = "Create the MVP admin and teacher users for local testing."

    def handle(self, *args, **options):
        users = [
            {
                "email": "admin@example.com",
                "password": "password",
                "name": "Admin User",
                "role": User.Roles.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
            {
                "email": "teacher@example.com",
                "password": "password",
                "name": "Mr Mensah",
                "role": User.Roles.TEACHER,
                "is_staff": False,
                "is_superuser": False,
            },
        ]

        for user_data in users:
            password = user_data.pop("password")
            user, created = User.objects.update_or_create(
                email=user_data["email"],
                defaults=user_data,
            )
            user.set_password(password)
            user.save()

            action = "Created" if created else "Updated"
            self.stdout.write(self.style.SUCCESS(f"{action} {user.email}"))
