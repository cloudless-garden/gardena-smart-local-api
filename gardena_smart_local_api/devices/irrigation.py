# SPDX-FileCopyrightText: 2026 GARDENA GmbH
#
# SPDX-License-Identifier: LGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import ClassVar, Protocol, cast

from ..messages import EgressMessageList
from ..resources import VALUE_TYPES, IpsoPath
from ._enums import _enum_or_none, _LowerNameEnum
from .gen1 import (
    Gen1BatteryMixin,
    Gen1Device,
    Gen1FrostWarningMixin,
    Gen1IdentifyMixin,
    _Gen1DeviceProtocol,
)
from .gen2 import (
    Gen2BatteryMixin,
    Gen2Device,
    Gen2FrostWarningMixin,
    Gen2IdentifyMixin,
    Gen2TemperatureMixin,
    _Gen2DeviceProtocol,
)

# Used to indicate that the action was initiated through WebSocket API.
COMMAND_SOURCE = "18"

# Default to 30 minutes for safety
DEFAULT_WATERING_DURATION = 1800


class TimeslotState(_LowerNameEnum):
    IDLE = 0
    SCHEDULED = 1
    WILL_START = 2
    SKIPPED = 3
    UNUSED = 4
    RUNNING = 5
    STOPPED = 6
    ERROR = 7
    OVERWRITTEN = 8
    DONE = 9
    DELETED = 10
    REQUESTED = 11


class PumpError(_LowerNameEnum):
    NONE = 0
    PUMP_NOT_FILLED = 1
    CLEAN_GASKET = 2
    CLEAN_FINE_MESH = 3
    SMALL_LEAKAGE = 4


class WaterControlValveError(_LowerNameEnum):
    NONE = 0
    VALVE_BROKEN = 1
    FROST_PREVENTS_STARTING = 2
    LOW_BATTERY_PREVENTS_STARTING = 3
    VALVE_POWER_SUPPLY_FAILED = 4


class IrrigationControlValveError(_LowerNameEnum):
    NONE = 0
    EXCEEDED_VALVES_LIMIT = 1
    VALVE_NOT_CONNECTED = 2
    EXCEEDED_CURRENT = 3
    EXCEEDED_TOTAL_CURRENT = 4
    MASTER_VALVE = 5
    DURATION_TOO_SHORT = 6


class ActuatorError(_LowerNameEnum):
    NONE = 0
    EXCEEDED_VALVES_LIMIT = 1
    VALVE_NOT_CONNECTED = 2
    EXCEEDED_CURRENT = 3
    EXCEEDED_TOTAL_CURRENT = 4
    MASTER_VALVE = 5
    DURATION_TOO_SHORT = 6
    SHORT_CIRCUIT = 7
    EXCEEDED_SWITCH_TIMEOUT = 8
    INSUFFICIENT_POWER_SUPPLY = 9
    INSUFFICIENT_TEMPERATURE = 10


class PumpOperatingMode(_LowerNameEnum):
    SCHEDULED = 0
    AUTOMATIC = 1


class PumpDrippingAlert(_LowerNameEnum):
    MINUTES_60 = 0
    MINUTES_2 = 1
    DRIPPING_ALERT_OFF = 2


class PumpMode(_LowerNameEnum):
    OFF = 0
    AUTO = 1


class PumpState(_LowerNameEnum):
    PUMP_IS_JUST_STARTING = 0
    WATER_IN_THE_PUMP_BODY = 1
    NO_WATER_IN_THE_PUMP_BODY = 2
    FLOW_AFTER_5S = 3
    NO_FLOW_AFTER_5S = 4


class Gen1IrrigationScheduleMixin:
    @property
    def schedule_config(self: _Gen1DeviceProtocol) -> bytes | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="schedule_config",
            )
        )
        return value if isinstance(value, bytes) else None

    @property
    def schedule_count(self: "Gen1IrrigationScheduleMixin") -> int:
        config = self.schedule_config
        return len(config) // 7 if config else 0

    def build_refresh_schedule_config_obj(
        self: _Gen1DeviceProtocol,
    ) -> EgressMessageList:
        return self.build_read_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="schedule_config",
            )
        )

    def build_clear_schedules_obj(self: _Gen1DeviceProtocol) -> EgressMessageList:
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="schedule_config",
            ),
            b"",
        )


def _get_used_schedule_slots(device: _Gen2DeviceProtocol) -> list[str]:
    used = []
    for instance_id in device.get_object_instance_ids("schedule"):
        schedule = device.get_object("schedule", instance_id)
        if schedule is None:
            continue
        for resource_name in schedule.list_resources():
            if device.get_resource("schedule", instance_id, resource_name):
                used.append(instance_id)
                break
    return used


class Gen2IrrigationScheduleMixin:
    """Schedules of Gen2 irrigation devices, one `schedule` instance each.

    The instances are slots that are never removed: deleting a schedule sets
    every resource of its instance to 0, and the gateway refuses to delete an
    instance.
    """

    @property
    def schedule_count(self: _Gen2DeviceProtocol) -> int:
        return len(_get_used_schedule_slots(self))

    def build_clear_schedules_obj(
        self: _Gen2DeviceProtocol,
    ) -> EgressMessageList:
        """Free every used schedule slot of the device, as the app does.

        Raises `ValueError` if the device has no schedules, as there is no
        request to send then.
        """
        used_slots = _get_used_schedule_slots(self)
        if not used_slots:
            raise ValueError("The device has no schedules to clear")
        instances: dict[str, dict[str, VALUE_TYPES]] = {}
        for instance_id in used_slots:
            schedule = self.get_object("schedule", instance_id)
            assert schedule is not None
            values: dict[str, VALUE_TYPES] = {}
            for resource_name in schedule.list_resources():
                values[resource_name] = 0
            instances[instance_id] = values
        return self.build_write_object_obj("schedule", instances)


class _ButtonTimeDeviceProtocol(Protocol):
    """Used to satisfy the type checker."""

    _button_time_ipso_names: ClassVar[tuple[str, str]]

    @property
    def valve_ids(self) -> list[int]: ...
    def get_value(self, path: IpsoPath) -> VALUE_TYPES | None: ...
    def build_read_value_obj(self, path: IpsoPath) -> EgressMessageList: ...
    def build_write_value_obj(
        self, path: IpsoPath, value: VALUE_TYPES
    ) -> EgressMessageList: ...
    def _button_config_time_path(self, valve_id: int) -> IpsoPath: ...


class ButtonTimeMixin:
    """Devices with a manual button whose default watering duration is configurable."""

    # (object_name, resource_name) of the button time resource.
    _button_time_ipso_names: ClassVar[tuple[str, str]]

    def _button_config_time_path(
        self: _ButtonTimeDeviceProtocol, valve_id: int
    ) -> IpsoPath:
        if valve_id not in self.valve_ids:
            raise ValueError(f"Invalid valve ID {valve_id}")
        object_name, resource_name = self._button_time_ipso_names
        return IpsoPath(
            object_name=object_name,
            object_instance_id=str(valve_id),
            resource_name=resource_name,
        )

    def get_button_config_time(
        self: _ButtonTimeDeviceProtocol, valve_id: int = 0
    ) -> int | None:
        value = self.get_value(self._button_config_time_path(valve_id))
        if isinstance(value, int):
            return value
        return None

    def build_refresh_button_config_time_obj(
        self: _ButtonTimeDeviceProtocol, valve_id: int = 0
    ) -> EgressMessageList:
        return self.build_read_value_obj(self._button_config_time_path(valve_id))

    def build_set_button_config_time_obj(
        self: _ButtonTimeDeviceProtocol, seconds: int, valve_id: int = 0
    ) -> EgressMessageList:
        return self.build_write_value_obj(
            self._button_config_time_path(valve_id), seconds
        )


class _ValveErrorDeviceProtocol(Protocol):
    """Used to satisfy the type checker."""

    @property
    def _valve_error_enum(self) -> type[_LowerNameEnum]: ...

    def _get_valve_error_code(self, valve_id: int) -> int | None: ...


class ValveErrorMixin[E: _LowerNameEnum]:
    """Devices that report an error per valve."""

    # Enum of the error codes, the same as E.
    _valve_error_enum: ClassVar[type[_LowerNameEnum]]

    def get_valve_error(self: _ValveErrorDeviceProtocol, valve_id: int = 0) -> E | None:
        return cast(
            E | None,
            _enum_or_none(self._valve_error_enum, self._get_valve_error_code(valve_id)),
        )


class _Gen1Irrigation(Gen1Device, ABC):
    @property
    @abstractmethod
    def valve_count(self) -> int: ...

    @property
    @abstractmethod
    def valve_ids(self) -> list[int]: ...

    def _build_set_watering_timer_obj(
        self, valve_id: int, seconds: int
    ) -> EgressMessageList:
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name=f"watering_timer_{valve_id + 1}",
            ),
            seconds,
        )

    def get_watering_timer(self, valve_id: int) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name=f"watering_timer_{valve_id + 1}",
            )
        )
        if isinstance(value, int):
            return value
        return None

    def is_valve_open(self, valve_id: int = 0) -> bool | None:
        if valve_id not in self.valve_ids:
            raise ValueError(f"Invalid valve ID {valve_id}")
        value = self.get_watering_timer(valve_id)
        if value is not None:
            return value != 0
        return None

    def _get_valve_error_code(self, valve_id: int) -> int | None:
        if valve_id not in self.valve_ids:
            raise ValueError(f"Invalid valve ID {valve_id}")
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name=f"valve_error_{valve_id + 1}",
            )
        )
        if isinstance(value, int):
            return value
        return None

    def build_reset_all_valve_errors_obj(self) -> EgressMessageList:
        return self.build_command_obj(self.get_command("reset_all_valve_errors"))

    def build_open_valve_obj(
        self, valve_id: int = 0, duration_seconds: int = DEFAULT_WATERING_DURATION
    ) -> EgressMessageList:
        if valve_id not in self.valve_ids:
            raise ValueError(f"Invalid valve ID {valve_id}")
        return self._build_set_watering_timer_obj(valve_id, duration_seconds)

    def build_close_valve_obj(self, valve_id: int = 0) -> EgressMessageList:
        if valve_id not in self.valve_ids:
            raise ValueError(f"Invalid valve ID {valve_id}")
        return self._build_set_watering_timer_obj(valve_id, 0)

    @abstractmethod
    def build_close_all_valves_obj(self) -> EgressMessageList: ...


class Gen1WaterControl(
    Gen1BatteryMixin,
    Gen1IdentifyMixin,
    Gen1FrostWarningMixin,
    Gen1IrrigationScheduleMixin,
    ButtonTimeMixin,
    _Gen1Irrigation,
    ValveErrorMixin[WaterControlValveError],
):
    _button_time_ipso_names = ("lemonbeat", "button_config_time")
    _valve_error_enum = WaterControlValveError

    @property
    def valve_count(self) -> int:
        return 1

    @property
    def valve_ids(self) -> list[int]:
        return [0]

    @property
    def button_config_time(self) -> int | None:
        return self.get_button_config_time()

    @property
    def temperature(self) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="ambient_temperature",
            )
        )
        if isinstance(value, int):
            return value
        return None

    def build_close_all_valves_obj(self) -> EgressMessageList:
        return self.build_close_valve_obj()


class Gen1IrrigationControl(
    Gen1IdentifyMixin,
    Gen1IrrigationScheduleMixin,
    _Gen1Irrigation,
    ValveErrorMixin[IrrigationControlValveError],
):
    # valve_error_1 to valve_error_6 belong to the six valves. valve_error_0 is
    # the error of the master valve, which the library does not support.
    _valve_error_enum = IrrigationControlValveError

    @property
    def valve_count(self) -> int:
        return 6

    @property
    def valve_ids(self) -> list[int]:
        return list(range(6))

    def build_close_valve_obj(self, valve_id: int = 0) -> EgressMessageList:
        return self._build_set_watering_timer_obj(valve_id, 0)

    def build_close_all_valves_obj(self) -> EgressMessageList:
        return self.build_command_obj(self.get_command("close_all_valves"))


class _Gen2Irrigation(
    Gen2IdentifyMixin,
    Gen2IrrigationScheduleMixin,
    Gen2Device,
    ValveErrorMixin[ActuatorError],
):
    _valve_error_enum = ActuatorError

    @property
    def valve_count(self) -> int:
        return len(self.valve_ids)

    @property
    def valve_ids(self) -> list[int]:
        return list(map(int, self.get_object_instance_ids("actuator")))

    def _get_valve_error_code(self, valve_id: int) -> int | None:
        if valve_id not in self.valve_ids:
            raise ValueError(f"Invalid valve ID {valve_id}")
        value = self.get_value(
            IpsoPath(
                object_name="actuator",
                object_instance_id=str(valve_id),
                resource_name="error",
            )
        )
        if isinstance(value, int):
            return value
        return None

    def build_open_valve_obj(
        self, valve_id: int = 0, duration_seconds: int = DEFAULT_WATERING_DURATION
    ) -> EgressMessageList:
        if valve_id not in self.valve_ids:
            raise ValueError(f"Invalid valve ID {valve_id}")
        return self.build_execute_obj(
            IpsoPath(
                object_name="actuator",
                object_instance_id=str(valve_id),
                resource_name="start",
            ),
            [COMMAND_SOURCE, str(duration_seconds)],
        )

    def build_close_valve_obj(self, valve_id: int = 0) -> EgressMessageList:
        if valve_id not in self.valve_ids:
            raise ValueError(f"Invalid valve ID {valve_id}")
        return self.build_execute_obj(
            IpsoPath(
                object_name="actuator",
                object_instance_id=str(valve_id),
                resource_name="stop",
            ),
            [COMMAND_SOURCE],
        )

    def build_close_all_valves_obj(self) -> EgressMessageList:
        return self.build_execute_obj(
            IpsoPath(
                object_name="sg_common",
                object_instance_id="0",
                resource_name="stop_all_actuators",
            ),
            [COMMAND_SOURCE],
        )

    def is_valve_open(self, valve_id: int = 0) -> bool | None:
        if valve_id not in self.valve_ids:
            raise ValueError(f"Invalid valve ID {valve_id}")
        for timeslot_id in self.get_object_instance_ids("timeslot"):
            if self.get_timeslot_state(int(timeslot_id)) != TimeslotState.RUNNING:
                continue
            actuator = self.get_value(
                IpsoPath(
                    object_name="timeslot",
                    object_instance_id=timeslot_id,
                    resource_name="actuator",
                )
            )
            if actuator == valve_id:
                return True
        return False

    def get_timeslot_state(self, timeslot_id: int) -> TimeslotState | None:
        value = self.get_value(
            IpsoPath(
                object_name="timeslot",
                object_instance_id=str(timeslot_id),
                resource_name="state",
            )
        )
        if isinstance(value, int):
            try:
                return TimeslotState(value)
            except ValueError:
                pass
        return None


class Gen2WaterControl(
    Gen2BatteryMixin,
    Gen2TemperatureMixin,
    Gen2FrostWarningMixin,
    ButtonTimeMixin,
    _Gen2Irrigation,
):
    _button_time_ipso_names = ("actuator", "default_duration_seconds")


class Gen2IrrigationControl(_Gen2Irrigation):
    pass


class Pump(
    Gen1IdentifyMixin, Gen1FrostWarningMixin, Gen1IrrigationScheduleMixin, Gen1Device
):
    @property
    def watering_timer(self) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="watering_timer_1",
            )
        )
        if isinstance(value, int):
            return value
        return None

    def build_start_obj(
        self, duration_seconds: int = DEFAULT_WATERING_DURATION
    ) -> EgressMessageList:
        # In automatic mode the pump decides for itself based on outlet
        # pressure and ignores manual start/stop writes, so sending one
        # would silently do nothing.
        if self.operating_mode == PumpOperatingMode.AUTOMATIC:
            raise ValueError(
                "Cannot manually start/stop the pump while it's in automatic mode"
            )
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="watering_timer_1",
            ),
            duration_seconds,
        )

    def build_stop_obj(self) -> EgressMessageList:
        return self.build_start_obj(0)

    @property
    def pump_mode(self) -> PumpMode | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="pump_mode",
            )
        )
        if isinstance(value, int):
            try:
                return PumpMode(value)
            except ValueError:
                pass
        return None

    @property
    def pump_state(self) -> PumpState | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="pump_state",
            )
        )
        if isinstance(value, int):
            try:
                return PumpState(value)
            except ValueError:
                pass
        return None

    @property
    def is_running(self) -> bool | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="pump_on_off",
            )
        )
        if isinstance(value, int):
            return value != 0
        return None

    @property
    def outlet_pressure(self) -> float | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="outlet_pressure",
            )
        )
        if isinstance(value, (int, float)):
            return float(value)
        return None

    @property
    def outlet_pressure_max(self) -> float | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="outlet_pressure_max",
            )
        )
        if isinstance(value, (int, float)):
            return float(value)
        return None

    @property
    def outlet_temperature(self) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="outlet_temperature",
            )
        )
        if isinstance(value, int):
            return value
        return None

    @property
    def outlet_temperature_max(self) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="outlet_temperature_max",
            )
        )
        if isinstance(value, int):
            return value
        return None

    @property
    def outlet_temperature_min(self) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="outlet_temperature_min",
            )
        )
        if isinstance(value, int):
            return value
        return None

    @property
    def flow_rate(self) -> int | None:
        # The device can report values from 100 to 13615. Therefore, even when the pump
        # is not running, a value of 100 gets reported.
        # The following condition avoids passing on obviously wrong values.
        if self.is_running is False:
            return 0
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="flow_rate",
            )
        )
        if isinstance(value, int):
            return value
        return None

    @property
    def flow_total(self) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="flow_total",
            )
        )
        if isinstance(value, int):
            return value
        return None

    @property
    def flow_since_last_reset(self) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="flow_since_last_reset",
            )
        )
        if isinstance(value, int):
            return value
        return None

    @property
    def operating_mode(self) -> PumpOperatingMode | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="operating_mode",
            )
        )
        if isinstance(value, int):
            try:
                return PumpOperatingMode(value)
            except ValueError:
                pass
        return None

    @property
    def turn_on_pressure(self) -> float | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="turn_on_pressure",
            )
        )
        if isinstance(value, (int, float)):
            return float(value)
        return None

    @property
    def dripping_alert(self) -> PumpDrippingAlert | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="dripping_alert",
            )
        )
        if isinstance(value, int):
            try:
                return PumpDrippingAlert(value)
            except ValueError:
                pass
        return None

    @property
    def pump_error(self) -> PumpError | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="valve_error_1",
            )
        )
        if isinstance(value, int):
            try:
                return PumpError(value)
            except ValueError:
                pass
        return None

    def build_set_operating_mode_obj(
        self, mode: PumpOperatingMode
    ) -> EgressMessageList:
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="operating_mode",
            ),
            mode.value,
        )

    def build_set_turn_on_pressure_obj(self, pressure: float) -> EgressMessageList:
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="turn_on_pressure",
            ),
            pressure,
        )

    def build_set_dripping_alert_obj(self, timeout: int) -> EgressMessageList:
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="dripping_alert",
            ),
            timeout,
        )

    def build_reset_flow_resettable_obj(self) -> EgressMessageList:
        return self.build_command_obj(self.get_command("reset_flow_resettable"))

    def build_reset_all_valve_errors_obj(self) -> EgressMessageList:
        return self.build_command_obj(self.get_command("reset_all_valve_errors"))

    def build_reset_outlet_temperature_min_max_obj(self) -> EgressMessageList:
        return self.build_command_obj(
            self.get_command("reset_outlet_temperature_min_max")
        )
