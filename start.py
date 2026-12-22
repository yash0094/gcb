"""Run the site on your own computer:  python start.py"""
import os
import subprocess
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ["DJANGO_DEBUG"] = "1"  # practice mode. Never use this on a live server.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")


def manage(*args):
    subprocess.run([sys.executable, "manage.py", *args], check=True)


manage("migrate")
manage("seed")
manage("add_listings")

has_admin = subprocess.run(
    [sys.executable, "-c",
     "import django; django.setup(); from accounts.models import User; "
     "raise SystemExit(0 if User.objects.filter(is_superuser=True).exists() else 1)"]
).returncode == 0
if not has_admin:
    print("\nCreate your admin login (the password will not show while you type):")
    manage("createsuperuser")

print("\nOpen http://127.0.0.1:8000 in your browser. Admin panel: http://127.0.0.1:8000/admin/")
print("Press Ctrl + C to stop.\n")
manage("runserver")
