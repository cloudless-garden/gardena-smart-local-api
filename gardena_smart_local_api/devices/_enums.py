# SPDX-FileCopyrightText: 2026 GARDENA GmbH
#
# SPDX-License-Identifier: LGPL-3.0-or-later

from enum import Enum

from ..resources import VALUE_TYPES


class _LowerNameEnum(Enum):
    def __str__(self):
        return self.name.lower()


def _enum_or_none[E: Enum](enum: type[E], value: VALUE_TYPES | None) -> E | None:
    """Return the member of `enum` for an integer value, None if there is none."""
    if isinstance(value, int):
        try:
            return enum(value)
        except ValueError:
            pass
    return None
