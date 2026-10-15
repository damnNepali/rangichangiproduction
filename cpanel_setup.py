"""One-click setup for cPanel, for hosts without a Terminal.

In cPanel > Setup Python App > your app, put "cpanel_setup.py" in "Execute python script" and press Run.
It is safe to run again after every update: it only applies what is new.
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.conf import settings  # noqa: E402
from django.contrib.auth import get_user_model  # noqa: E402
from django.core.management import call_command  # noqa: E402

print("1/4 Updating the database ...")
call_command("migrate", interactive=False, verbosity=1)

print("2/4 Collecting styles and scripts ...")
call_command("collectstatic", interactive=False, verbosity=0)

print("3/4 Adding starter packages (only if there are none) ...")
call_command("seed")

print("4/4 Checking the studio login ...")
User = get_user_model()
name, password = os.environ.get("ADMIN_USERNAME", ""), os.environ.get("ADMIN_PASSWORD", "")
if name and password and not User.objects.filter(username=name).exists():
    User.objects.create_superuser(name, os.environ.get("ADMIN_EMAIL", ""), password)
    print(f"   Created login '{name}'. Remove ADMIN_PASSWORD from .env now.")
elif not User.objects.filter(is_superuser=True).exists():
    print("   No login yet: put ADMIN_USERNAME and ADMIN_PASSWORD in .env and run this again.")
else:
    print("   Login already exists.")

os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
os.makedirs(os.path.join(BASE, "tmp"), exist_ok=True)
open(os.path.join(BASE, "tmp", "restart.txt"), "w").close()  # tells Passenger to reload the site
print("Done. The site has been restarted.")
