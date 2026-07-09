from __future__ import annotations

from typing import Any

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

User = get_user_model()


class UserService:
    writable_fields = {
        "email",
        "phone",
        "first_name",
        "last_name",
        "gender",
        "role",
        "is_active",
        "account_non_expired",
        "credentials_non_expired",
        "account_non_locked",
    }

    @classmethod
    @transaction.atomic
    def create_user(cls, data: dict[str, Any]):
        password = data.pop("password")
        validate_password(password)
        return User.objects.create_user(password=password, **data)

    @classmethod
    @transaction.atomic
    def update_user(cls, user, data: dict[str, Any]):
        password = data.pop("password", None)

        for field, value in data.items():
            if field in cls.writable_fields:
                setattr(user, field, value)

        if password:
            validate_password(password, user=user)
            user.set_password(password)

        user.save()
        return user

    @classmethod
    @transaction.atomic
    def change_password(cls, user, new_password: str):
        validate_password(new_password, user=user)
        user.set_password(new_password)
        user.save(update_fields=("password", "updated_at"))
        return user
