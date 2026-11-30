from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from gestantes.cuentas_prueba import CLAVE_PRUEBA, CUENTAS_PRUEBA


class Command(BaseCommand):
    help = "Crea las dos cuentas locales de prueba sin cambiar usuarios o contraseñas existentes."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.MATERNA_ACCESO_LOCAL:
            raise CommandError("Las cuentas de prueba se preparan solo para el uso local.")
        User = get_user_model()
        creadas = 0
        for cuenta in CUENTAS_PRUEBA:
            _, created = User.objects.get_or_create(
                username=cuenta["usuario"],
                defaults={
                    "first_name": cuenta["nombre"],
                    "password": lambda: make_password(CLAVE_PRUEBA),
                    "is_active": True, "is_staff": False, "is_superuser": False,
                },
            )
            creadas += int(created)
        self.stdout.write(self.style.SUCCESS(
            f"Cuentas locales de prueba listas: {creadas} nuevas, {len(CUENTAS_PRUEBA) - creadas} existentes."
        ))
