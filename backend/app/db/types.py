from enum import Enum

from sqlalchemy import Enum as SAEnum


def pg_enum(enum_type: type[Enum], name: str) -> SAEnum:
    return SAEnum(
        enum_type,
        name=name,
        values_callable=lambda members: [member.value for member in members],
        validate_strings=True,
    )
