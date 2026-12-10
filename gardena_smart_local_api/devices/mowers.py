# SPDX-FileCopyrightText: 2026 GARDENA GmbH
#
# SPDX-License-Identifier: LGPL-3.0-or-later

import struct
from typing import Any

from pydantic import BaseModel, model_validator

from ..messages import EgressMessageList
from ..resources import IpsoPath
from ._enums import _enum_or_none, _LowerNameEnum
from .gen1 import Gen1BatteryMixin, Gen1Device
from .gen2 import Gen2BatteryMixin, Gen2Device

_LAT_LONG_SCALE = 1e-7
_HEADING_SCALE = 0.1


class MowerState(_LowerNameEnum):
    UNKNOWN = 0
    PARKED = 1
    LEAVING = 2
    MOWING = 3
    PAUSED = 4
    RETURNING = 5
    CHARGING = 6
    ERROR = 7


class MowerError(_LowerNameEnum):
    """Error codes reported by GARDENA mowers."""

    NO_MESSAGE = 0
    OUTSIDE = 1
    NO_LOOP_SIGNAL = 2
    WRONG_LOOP_SIGNAL = 3
    F1_LOOP_SENSOR = 4
    R1_LOOP_SENSOR = 5
    LEFT_LOOP_SENSOR = 6
    RIGHT_LOOP_SENSOR = 7
    WRONG_PIN = 8
    TRAPPED = 9
    UPSIDE_DOWN = 10
    BATTERY_LOW = 11
    BATTERY_EMPTY = 12
    NO_DRIVE = 13
    TEMPORARY_LIFT = 14
    LIFT = 15
    STUCK_IN_CS = 16
    DOCKING_FAILURE = 17
    R_COLLISION_SENSOR = 18
    F_COLLISION_SENSOR = 19
    R_WHEEL_BLOCKED = 20
    L_WHEEL_BLOCKED = 21
    R_WHEEL_DRIVE = 22
    L_WHEEL_DRIVE = 23
    CUTTING_DRIVE = 24
    CUTTING_BLOCKED = 25
    INVALID_MOWER = 26
    CONFIGURATION_RESTORED = 27
    NVRAM_DEFECT = 28
    STEEP_SLOPE = 29
    BATTERY_FAIL = 30
    STOP_BUTTON_FAIL = 31
    TILT_SENSOR = 32
    MAX_ANGLE = 33
    ANGLE_CUTTING_MEANS_OFF = 34
    R_WHEEL_OVERLOAD = 35
    L_WHEEL_OVERLOAD = 36
    CHARGER_DEFECT = 37
    SLAVE_MCU_LOST = 38
    CUTTING_OVERLOAD = 39
    CUTTING_HEIGHT_RANGE = 40
    CUTTING_HEIGHT_DRIFT = 41
    CUTTING_HEIGHT_LIMITED = 42
    CUTTING_HEIGHT_DRIVE = 43
    CUTTING_HEIGHT_CURRENT = 44
    CUTTING_HEIGHT_DIRECTION = 45
    CUTTING_HEIGHT_BLOCKED = 46
    CUTTING_HEIGHT_PROBLEM = 47
    MOWER_TO_CS_COM = 48
    ULTRASONIC_ERROR = 49
    GUIDE1_NOT_PRESENT = 50
    GUIDE2_NOT_PRESENT = 51
    GUIDE3_NOT_PRESENT = 52
    GPS_ERROR = 53
    WEAK_GPS_SIGNAL = 54
    FOLLOW_BOUNDARY_AROUND = 55
    GUIDE_CALIBRATION_OK = 56
    GUIDE_CALIBRATION_FAILED = 57
    BAT_TYPE_SENSOR_FAILED_A = 58
    BAT_TYPE_SENSOR_FAILED_B = 59
    BAT_TEMP_SENSOR_FAILED_A = 60
    BAT_TEMP_SENSOR_FAILED_B = 61
    HIGH_LOW_BAT_TEMP_A = 62
    HIGH_LOW_BAT_TEMP_B = 63
    TOO_LOW_VOLTAGE_BAT_A = 64
    TOO_LOW_VOLTAGE_BAT_B = 65
    NO_VALID_BATTERY = 66
    TOO_MANY_BATTERIES = 67
    FEW_BATTERIES = 68
    ALARM_MAIN_SWITCH = 69
    ALARM_STOP_BUTTON = 70
    ALARM_LIFTED = 71
    ALARM_UPSIDE_DOWN = 72
    ALARM_MOTION = 73
    ALARM_GEOFENCE = 74
    CS_COM_OK = 75
    CS_COM_FAILED = 76
    COM_BOARD_NOT_AVAILABLE = 77
    SLIPPED = 78
    INVALID_BATTERY_COMBINATION = 79
    IMBALANCED_CUTTING_DISK = 80
    SAFETY_FUNCTION_FAULTY = 81
    RR_WHEEL_BLOCKED = 82
    RL_WHEEL_BLOCKED = 83
    RR_WHEEL_DRIVE = 84
    RL_WHEEL_DRIVE = 85
    REAR_RIGHT_WHEEL_OVERLOADED = 86
    REAR_LEFT_WHEEL_OVERLOADED = 87
    ANGULAR_SENSOR_DEFECT = 88
    INVALID_SYSTEM_CONF = 89
    NO_POWER_IN_CS = 90
    SWITCH_CORD_SENSOR_DEFECT = 91
    MAP_NOT_VALID = 92
    NO_POSITION = 93
    NO_RS_COMMUNICATION = 94
    FOLDING_SENSOR_ACTIVATED = 95
    RIGHT_BRUSH_MOTOR_OVERLOADED = 96
    LEFT_BRUSH_MOTOR_OVERLOADED = 97
    ULTRASONIC_SENSOR_1_DEFECT = 98
    ULTRASONIC_SENSOR_2_DEFECT = 99
    ULTRASONIC_SENSOR_3_DEFECT = 100
    ULTRASONIC_SENSOR_4_DEFECT = 101
    CUTTING_DRIVE_MOTOR_1_DEFECT = 102
    CUTTING_DRIVE_MOTOR_2_DEFECT = 103
    CUTTING_DRIVE_MOTOR_3_DEFECT = 104
    LIFT_SENSOR_DEFECT = 105
    COLLISION_SENSOR_DEFECT = 106
    DOCKING_SENSOR_DEFECT = 107
    FOLDING_CUTTING_DECK_SENSOR_DEFECT = 108
    LOOP_SENSOR_DEFECT = 109
    COLLISION_SENSOR_ERROR = 110
    NO_CONFIRMED_POSITION = 111
    MAJOR_CUTTING_DISK_IMBALANCE = 112
    COMPLEX_WORKING_AREA = 113
    TOO_HIGH_DISCHARGE_CURRENT = 114
    TOO_HIGH_INTERNAL_CURRENT = 115
    HIGH_CHARGING_POWER_LOSS = 116
    HIGH_INTERNAL_POWER_LOSS = 117
    CHARGING_SYSTEM_DEFECT = 118
    MOBILE_LOOP_DEFECT = 119
    INTERNAL_VOLTAGE_ERROR = 120
    HIGH_INTERNAL_TEMPERATURE = 121
    DESTINATION_NOT_REACHABLE = 123
    DESTINATION_NOT_REACHABLE_WARNING = 124
    BATTERY_NEEDS_REPLACEMENT_WARNING = 125
    BATTERY_NEAR_END_OF_LIFE = 126
    BATTERY_FET_ERROR = 127
    MULTIPLE_REFERENCE_STATIONS = 128
    EDGEMOTOR_BLOCKED = 129
    EDGEMOTOR_IMBALANCED = 130
    LIFTED_IN_LINK_ARM = 131
    EPOS_ACCESSORY_MISSING = 132
    BLUETOOTH_COM_WITH_CS_FAILED = 133
    INVALID_SW_CONFIGURATION = 134
    RADAR_ERROR = 135
    WORK_AREA_TAMPERED = 136
    LOST_WHEEL_BRUSH = 141
    ACCESSORY_POWER_ANOMALY = 143
    LOOP_WIRE_BROKEN = 144
    NO_CORRECTION_DATA = 145
    NO_ACTIVE_SUBSCRIPTION = 146
    CHASSIS_COLLISION = 148
    NO_CHARGING_STATION_SIGNAL = 161


class _Gen1MowerStatus(_LowerNameEnum):
    PAUSED = 0
    OK_CUTTING_AUTO = 1
    OK_SEARCHING_CS = 2
    OK_CHARGING = 3
    OK_LEAVING_CS = 4
    WAIT_SOFTWARE_DOWNLOAD = 5
    WAIT_POWER_UP = 6
    PARKED_WEEK_TIMER = 7
    PARKED_BY_USER = 8
    OFF_MAIN_SWITCH = 9
    WAIT_STOP_PRESSED = 10
    UNKNOWN = 11
    ERROR = 12
    ERROR_POWER_UP = 13
    WAIT = 14
    OK_CUTTING_MANUAL = 15
    PARKED_AUTOTIMER = 16
    PARKED_DAY_LIMIT = 17
    PARKED_FROST = 18


class _Gen2MowerState(_LowerNameEnum):
    OFF = 0
    WAIT_FOR_SAFETYPIN = 1
    STOPPED = 2
    FATAL_ERROR = 3
    PENDING_START = 4
    PAUSED = 5
    IN_OPERATION = 6
    RESTRICTED = 7
    ERROR = 8


class _Gen2MowerActivity(_LowerNameEnum):
    NONE = 0
    CHARGING = 1
    GOING_OUT = 2
    MOWING = 3
    GOING_HOME = 4
    PARKED = 5
    STOPPED_IN_GARDEN = 6


class _Gen1Mower(Gen1BatteryMixin, Gen1Device):
    """Robotic lawn mower base class"""

    def _get_int(self, resource_name: str) -> int | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name=resource_name,
            )
        )
        return value if isinstance(value, int) else None

    @property
    def running_time(self) -> int | None:
        """Hours the wheel motors have been running."""
        return self._get_int("running_time")

    @property
    def cutting_time(self) -> int | None:
        """Hours the cutting disc has been running."""
        return self._get_int("cutting_time")

    @property
    def charging_cycles(self) -> int | None:
        """Number of completed charging cycles."""
        return self._get_int("charging_cycles")

    @property
    def collisions(self) -> int | None:
        """Total number of collisions."""
        return self._get_int("collisions")

    @property
    def error_code(self) -> int | None:
        """Code of the last error the mower reported."""
        return self._get_int("last_error_code")

    @property
    def error(self) -> MowerError | None:
        """The last error as a `MowerError`, None if the code is unknown."""
        return _enum_or_none(MowerError, self.error_code)

    @property
    def _status(self) -> _Gen1MowerStatus | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="status",
            )
        )
        if isinstance(value, int):
            try:
                return _Gen1MowerStatus(value)
            except ValueError:
                pass
        return None

    @property
    def state(self) -> MowerState:
        match self._status:
            case (
                _Gen1MowerStatus.PARKED_WEEK_TIMER
                | _Gen1MowerStatus.PARKED_BY_USER
                | _Gen1MowerStatus.PARKED_AUTOTIMER
                | _Gen1MowerStatus.PARKED_DAY_LIMIT
                | _Gen1MowerStatus.PARKED_FROST
            ):
                return MowerState.PARKED
            case _Gen1MowerStatus.OK_LEAVING_CS:
                return MowerState.LEAVING
            case _Gen1MowerStatus.OK_CUTTING_AUTO | _Gen1MowerStatus.OK_CUTTING_MANUAL:
                return MowerState.MOWING
            case (
                _Gen1MowerStatus.PAUSED
                | _Gen1MowerStatus.WAIT
                | _Gen1MowerStatus.WAIT_POWER_UP
                | _Gen1MowerStatus.WAIT_SOFTWARE_DOWNLOAD
                | _Gen1MowerStatus.WAIT_STOP_PRESSED
                | _Gen1MowerStatus.OFF_MAIN_SWITCH
            ):
                return MowerState.PAUSED
            case _Gen1MowerStatus.OK_SEARCHING_CS:
                return MowerState.RETURNING
            case _Gen1MowerStatus.OK_CHARGING:
                return MowerState.CHARGING
            case _Gen1MowerStatus.ERROR | _Gen1MowerStatus.ERROR_POWER_UP:
                return MowerState.ERROR
        return MowerState.UNKNOWN

    def build_stop_mowing_obj(self) -> EgressMessageList:
        """Park until further notice.

        Returns:
            EgressMessageList ready to be sent to the local GARDENA smart API.
        """
        # A date far in the future (2042-12-31 22:00 > now + 65535 minutes)
        data = (2042).to_bytes(2, "little") + bytes([12, 31, 22, 0])

        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="action_paused_until_1",
            ),
            data,
        )


class Gen1Mower1(_Gen1Mower):
    """Robotic lawn mower"""

    def build_start_mowing_obj(self, seconds: int) -> EgressMessageList:
        """Start mowing for given duration.

        Args:
            seconds: Duration in seconds (0: park until next schedule).

        Returns:
            EgressMessageList ready to be sent to the local GARDENA smart API.
        """
        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="mower_timer",
            ),
            seconds,
        )


class Gen1MowerPosition(BaseModel):
    latitude: float
    longitude: float
    heading: float | None
    lona_is_ready: bool
    gnss_latitude: float
    gnss_longitude: float
    gnss_horizontal_accuracy: int
    compass_heading: float
    compass_is_calibrated: bool

    @model_validator(mode="before")
    @classmethod
    def validate_from_bytes(cls, data: Any) -> Any:
        """Allow deserialization from the raw 26-byte position payload."""
        if isinstance(data, bytes):
            try:
                (
                    gnss_latitude,
                    gnss_longitude,
                    gnss_horizontal_accuracy,
                    real_time_latitude,
                    real_time_longitude,
                    real_time_heading,
                    real_time_is_ready,
                    compass_heading,
                    compass_is_calibrated,
                ) = struct.Struct(">2iI2ih?h?").unpack(data)
            except struct.error as err:
                raise ValueError("Invalid position data") from err
            return {
                "latitude": real_time_latitude * _LAT_LONG_SCALE,
                "longitude": real_time_longitude * _LAT_LONG_SCALE,
                "heading": real_time_heading * _HEADING_SCALE
                if real_time_is_ready or compass_is_calibrated
                else None,
                "lona_is_ready": real_time_is_ready,
                "gnss_latitude": gnss_latitude * _LAT_LONG_SCALE,
                "gnss_longitude": gnss_longitude * _LAT_LONG_SCALE,
                "gnss_horizontal_accuracy": gnss_horizontal_accuracy,
                "compass_heading": compass_heading * _HEADING_SCALE,
                "compass_is_calibrated": compass_is_calibrated,
            }
        return data


class Gen1Mower2(_Gen1Mower):
    """Robotic lawn mower with LONA"""

    @property
    def position(self) -> Gen1MowerPosition | None:
        value = self.get_value(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="position",
            )
        )
        if isinstance(value, bytes):
            try:
                return Gen1MowerPosition.model_validate(value)
            except ValueError:
                pass
        return None

    def build_start_mowing_obj(
        self, seconds: int, meters_from_cs: int = 0
    ) -> EgressMessageList:
        """Start mowing from given starting point, for given duration.

        Args:
            seconds: Duration in seconds (0: park until next schedule).
            meters_from_cs: Distance from the charging station in meters
                            (0: default starting point).

        Returns:
            EgressMessageList ready to be sent to the local GARDENA smart API.
        """
        data = meters_from_cs.to_bytes(2, "big") + seconds.to_bytes(4, "big")

        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="mower_timer_with_distance",
            ),
            data,
        )

    def build_start_position_reporting_obj(self, seconds: int) -> EgressMessageList:
        """Start position reporting for given duration.

        Args:
            seconds: Duration in seconds (0: stop reporting).

        Returns:
            EgressMessageList ready to be sent to the local GARDENA smart API.
        """
        MIN_TIMEOUT = 0
        MAX_TIMEOUT = 3600
        if seconds < MIN_TIMEOUT:
            raise ValueError(
                f"Duration must be greater than or equal to {MIN_TIMEOUT} seconds"
            )
        elif seconds > MAX_TIMEOUT:
            raise ValueError(
                f"Duration must be less than or equal to {MAX_TIMEOUT} seconds"
            )

        return self.build_write_value_obj(
            IpsoPath(
                object_name="lemonbeat",
                object_instance_id="0",
                resource_name="position_timer",
            ),
            seconds,
        )


class Gen2MowerPosition(BaseModel):
    latitude: float
    longitude: float
    accuracy: int
    heading: float
    heading_accuracy: float

    @classmethod
    def from_raw(
        cls,
        latitude: int,
        longitude: int,
        accuracy: int,
        heading: int,
        heading_accuracy: int,
    ) -> "Gen2MowerPosition":
        return cls(
            latitude=latitude * _LAT_LONG_SCALE,
            longitude=longitude * _LAT_LONG_SCALE,
            accuracy=accuracy,
            heading=heading * _HEADING_SCALE,
            heading_accuracy=heading_accuracy * _HEADING_SCALE,
        )


class Gen2Mower(Gen2BatteryMixin, Gen2Device):
    @property
    def error_code(self) -> int | None:
        """Code of the error the mower reports."""
        value = self.get_value(
            IpsoPath(
                object_name="mower_app",
                object_instance_id="0",
                resource_name="error",
            )
        )
        return value if isinstance(value, int) else None

    @property
    def error(self) -> MowerError | None:
        """The error as a `MowerError`, None if the code is unknown."""
        return _enum_or_none(MowerError, self.error_code)

    @property
    def _activity(self) -> _Gen2MowerActivity | None:
        value = self.get_value(
            IpsoPath(
                object_name="mower_app",
                object_instance_id="0",
                resource_name="activity",
            )
        )
        if isinstance(value, int):
            try:
                return _Gen2MowerActivity(value)
            except ValueError:
                pass
        return None

    @property
    def _state(self) -> _Gen2MowerState | None:
        value = self.get_value(
            IpsoPath(
                object_name="mower_app",
                object_instance_id="0",
                resource_name="state",
            )
        )
        if isinstance(value, int):
            try:
                return _Gen2MowerState(value)
            except ValueError:
                pass
        return None

    @property
    def state(self) -> MowerState:
        match self._activity:
            case _Gen2MowerActivity.PARKED:
                return MowerState.PARKED
            case _Gen2MowerActivity.GOING_OUT:
                return MowerState.LEAVING
            case _Gen2MowerActivity.MOWING:
                return MowerState.MOWING
            case _Gen2MowerActivity.GOING_HOME:
                return MowerState.RETURNING
            case _Gen2MowerActivity.CHARGING:
                return MowerState.CHARGING
            case _Gen2MowerActivity.NONE:
                match self._state:
                    case _Gen2MowerState.PAUSED:
                        return MowerState.PAUSED
                    case _Gen2MowerState.ERROR | _Gen2MowerState.FATAL_ERROR:
                        return MowerState.ERROR
        return MowerState.UNKNOWN

    @property
    def position(self) -> Gen2MowerPosition | None:
        def raw_value(resource_name: str) -> int | None:
            value = self.get_value(
                IpsoPath(
                    object_name="smart_system_mower_api",
                    object_instance_id="0",
                    resource_name=resource_name,
                )
            )
            return value if isinstance(value, int) else None

        latitude = raw_value("position__latitude")
        longitude = raw_value("position__longitude")
        accuracy = raw_value("position__accuracy")
        heading = raw_value("position__heading")
        heading_accuracy = raw_value("position__heading_accuracy")
        if (
            latitude is None
            or longitude is None
            or accuracy is None
            or heading is None
            or heading_accuracy is None
        ):
            return None
        return Gen2MowerPosition.from_raw(
            latitude, longitude, accuracy, heading, heading_accuracy
        )

    def build_start_mowing_obj(
        self, seconds: int, zone: int | None = None
    ) -> EgressMessageList:
        """Start mowing for given duration.

        Args:
            seconds: Duration in seconds (0: park until next schedule).
            zone: An optional ID of the zone to mow in.

        Returns:
            EgressMessageList ready to be sent to the local GARDENA smart API.
        """
        resource_name = "manual_start"
        data = [str(seconds)]
        if zone is not None:
            resource_name = "manual_start_in_zone"
            data.append(str(zone))

        return self.build_execute_obj(
            IpsoPath(
                object_name="smart_system_mower_api",
                object_instance_id="0",
                resource_name=resource_name,
            ),
            data,
        )

    def build_stop_mowing_obj(self) -> EgressMessageList:
        """Park until further notice.

        Returns:
            EgressMessageList ready to be sent to the local GARDENA smart API.
        """
        return self.build_execute_obj(
            IpsoPath(
                object_name="smart_system_mower_api",
                object_instance_id="0",
                resource_name="park_until_further_notice",
            ),
            None,
        )

    def build_pause_mowing_obj(self) -> EgressMessageList:
        """Pause at current position.

        Returns:
            EgressMessageList ready to be sent to the local GARDENA smart API.
        """
        return self.build_execute_obj(
            IpsoPath(
                object_name="mower_app",
                object_instance_id="0",
                resource_name="pause",
            ),
            None,
        )

    def build_start_position_reporting_obj(self, seconds: int) -> EgressMessageList:
        """Start position reporting for given duration.

        Args:
            seconds: Duration in seconds.

        Returns:
            EgressMessageList ready to be sent to the local GARDENA smart API.
        """
        INTERVAL = 3  # seconds, same value as GARDENA app
        MIN_TIMEOUT = 60
        MAX_TIMEOUT = 3600
        if seconds < MIN_TIMEOUT:
            raise ValueError(
                f"Duration must be greater than or equal to {MIN_TIMEOUT} seconds"
            )
        elif seconds > MAX_TIMEOUT:
            raise ValueError(
                f"Duration must be less than or equal to {MAX_TIMEOUT} seconds"
            )

        return self.build_execute_obj(
            IpsoPath(
                object_name="smart_system_mower_api",
                object_instance_id="0",
                resource_name="start_position_timer",
            ),
            [str(seconds), str(INTERVAL)],
        )
