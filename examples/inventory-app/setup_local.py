"""Create a private local secret once; never replace an existing one."""
from pathlib import Path
import os
import secrets

path = Path(__file__).resolve().parent / ".secret-key"
try:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    print("Local secret already exists")
else:
    with os.fdopen(descriptor, "w") as stream:
        stream.write(secrets.token_urlsafe(48) + "\n")
    print("Created local secret")
