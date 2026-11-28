# SPDX-FileCopyrightText: 2026 GARDENA GmbH
#
# SPDX-License-Identifier: LGPL-3.0-or-later

import pytest

from gardena_smart_local_api.devices.device_builder import create_devices_from_messages
from gardena_smart_local_api.devices.gen1 import (
    Gen1BatteryMixin,
    Gen1Device,
)
from gardena_smart_local_api.devices.irrigation import Gen1WaterControl
from gardena_smart_local_api.messages import IngressMessageList
from gardena_smart_local_api.utils.schedules import Gen1ScheduleEntry, Gen1Weekday


@pytest.mark.asyncio
async def test_gen1_device_is_gen1(water_control_message):
    water_control = list(
        (await create_devices_from_messages(water_control_message)).values()
    )[0]
    assert isinstance(water_control, Gen1Device)


@pytest.mark.asyncio
async def test_gen1_serial_number(water_control):
    serial_number = water_control.serial_number
    assert serial_number is not None
    assert isinstance(serial_number, str)
    assert len(serial_number) > 0


@pytest.mark.asyncio
async def test_gen1_online_status(water_control):
    online = water_control.is_online
    assert online is not None
    assert isinstance(online, bool)


@pytest.mark.asyncio
async def test_gen1_rf_link_quality(water_control):
    rf_quality = water_control.rf_link_quality
    # rf_link_quality might be None for some devices
    if rf_quality is not None:
        assert isinstance(rf_quality, int)
        assert 0 <= rf_quality <= 100


@pytest.mark.asyncio
async def test_water_control_specific(water_control):
    assert isinstance(water_control, Gen1WaterControl)
    assert isinstance(water_control, Gen1BatteryMixin)

    battery_level = water_control.battery_level
    assert battery_level is not None
    assert isinstance(battery_level, float)
    assert 0 <= battery_level <= 100

    button_config_time = water_control.button_config_time
    if button_config_time is not None:
        assert isinstance(button_config_time, int)

    serial_number = water_control.serial_number
    assert serial_number is not None
    assert isinstance(serial_number, str)
    assert serial_number == "00095101"


@pytest.mark.asyncio
async def test_gen1_build_command_obj(water_control):
    request_list = water_control.build_command_obj(3)
    request = request_list.root[0]

    assert request.op == "write"
    assert request.entity.device == water_control.id
    assert request.entity.service == "lemonbeatd"
    assert request.entity.path.object_name == "lemonbeat"
    assert request.entity.path.object_instance_id == "0"
    assert request.entity.path.resource_name == "command"
    assert request.payload == {"vi": 3}


@pytest.mark.asyncio
async def test_gen1_build_write_schedules_obj(water_control):
    entry = Gen1ScheduleEntry(
        schedule_id=0x80,
        weekdays=Gen1Weekday(0x7F),
        start_hour=6,
        start_minute=0,
        duration_minutes=30,
        action=0,
    )
    request = water_control.build_write_schedules_obj([entry]).root[0]

    assert request.op == "write"
    assert request.entity.device == water_control.id
    assert request.entity.path.object_name == "lemonbeat"
    assert request.entity.path.object_instance_id == "0"
    assert request.entity.path.resource_name == "schedule_config"
    assert request.payload == {"vo": "gH8GAB4AAA=="}


@pytest.mark.asyncio
async def test_gen1_build_clear_schedules_obj(water_control):
    request = water_control.build_clear_schedules_obj().root[0]

    assert request.op == "write"
    assert request.entity.path.resource_name == "schedule_config"
    assert request.payload == {"vo": ""}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("watering_timer", "expected"),
    [(3597, True), (-3597, True), (0, False)],
)
async def test_gen1_is_valve_open_scheduled_watering(
    water_control, watering_timer, expected
):
    event = IngressMessageList.model_validate_json(f"""
        [
          {{
            "entity": {{ "device": "{water_control.id}", "path": "lemonbeat/0" }},
            "metadata": {{ "sequence": 1, "source": "lemonbeatd" }},
            "op": "update",
            "payload": {{
              "watering_timer_1": {{ "ts": 1774970419, "vi": {watering_timer} }},
              "_urn": "urn:oma:lwm2m:x:31000"
            }}
          }}
        ]
        """)
    water_control.update_data(event.root[0])

    assert water_control.is_valve_open(0) is expected
