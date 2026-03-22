import sys
import types
from importlib import metadata
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

_original_version = metadata.version


def _patched_version(name: str) -> str:
    if name == "email-validator":
        return "2.0.0"
    return _original_version(name)


metadata.version = _patched_version

if "email_validator" not in sys.modules:
    email_validator = types.ModuleType("email_validator")

    class EmailNotValidError(ValueError):
        pass

    def validate_email(email, *args, **kwargs):
        local_part = email.split("@", 1)[0] if "@" in email else email
        return types.SimpleNamespace(email=email, normalized=email, local_part=local_part)

    email_validator.EmailNotValidError = EmailNotValidError
    email_validator.validate_email = validate_email
    email_validator.__version__ = "2.0.0"
    sys.modules["email_validator"] = email_validator
