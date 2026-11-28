# SPDX-FileCopyrightText: 2026 GARDENA GmbH
#
# SPDX-License-Identifier: LGPL-3.0-or-later

from ..messages import EgressMessageList
from ..resources import IpsoPath
from ..utils.schedules import Gen1SunScheduleEntry, build_gen1_sun_schedule_config
from .gen1 import Gen1Device, Gen1IdentifyMixin


class PowerAdapter(Gen1IdentifyMixin, Gen1Device):
    @property
    def power_timer(self) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="power_timer",
            )
        )
        if isinstance(value, int):
            return value
        return None

    @property
    def is_output_enabled(self) -> bool | None:
        if (value := self.power_timer) is not None:
            return value != 0
        return None

    def build_enable_output_obj(self, seconds: int) -> EgressMessageList:
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="power_timer",
            ),
            seconds,
        )

    def build_disable_output_obj(self) -> EgressMessageList:
        return self.build_enable_output_obj(0)

    @property
    def sun_schedule_config(self) -> bytes | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="sun_schedule_config",
            )
        )
        return value if isinstance(value, bytes) else None

    @property
    def schedule_count(self) -> int:
        config = self.sun_schedule_config
        return len(config) // 7 if config else 0

    def build_refresh_sun_schedule_config_obj(self) -> EgressMessageList:
        return self.build_read_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="sun_schedule_config",
            )
        )

    def build_write_schedules_obj(
        self, entries: list[Gen1SunScheduleEntry]
    ) -> EgressMessageList:
        """Replace all schedules of the device with the given entries."""
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="sun_schedule_config",
            ),
            build_gen1_sun_schedule_config(entries),
        )

    def build_clear_schedules_obj(self) -> EgressMessageList:
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="sun_schedule_config",
            ),
            b"",
        )
