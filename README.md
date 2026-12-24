<!--
SPDX-FileCopyrightText: 2026 GARDENA GmbH

SPDX-License-Identifier: LGPL-3.0-or-later
-->

# Python library for GARDENA smart local API

Enables controlling and monitoring GARDENA smart devices in the local network, without going through the cloud.

## Supported Devices

| Device                             | Article Number                             | Model (EAN suffix) | Stack   |
| ---------------------------------- | ------------------------------------------ | ------------------ | ------- |
| smart Sensor                       | 19030-20                                   | 18845              | 1st gen |
| smart Sensor II                    | 19040-20                                   | 19040              | 1st gen |
| smart Water Control                | 19031-20                                   | 18869              | 1st gen |
| smart Water Control                | 19033-20                                   | 2812               | 2nd gen |
| smart Dual Water Control           | 19034-20                                   | 2814               | 2nd gen |
| smart Pipeline Water Control       | 19050-20                                   | 2826               | 2nd gen |
| smart Automatic Home & Garden Pump | 19080-20                                   | 22538              | 1st gen |
| smart Irrigation Control           | 19032-20                                   | 31653              | 1st gen |
| smart Irrigation Control           | 19035-20                                   | 469                | 2nd gen |
| smart Power Adapter                | 19095-20                                   | 35279              | 1st gen |
| smart SILENO                       | 19060-20, 19060-60                         | 6146               | 1st gen |
| smart SILENO+                      | 19061-20, 19061-60, 19064-60, 19065-60     | 6146               | 1st gen |
| smart SILENO city                  | 19066-20, 19069-20                         | 29694              | 1st gen |
| smart SILENO life                  | 19113-20, 19114-20, 19115-20               | 29694              | 1st gen |
| smart SILENO city (with LONA)      | 19602-66, 19603-60, 19605-60               | 53988              | 1st gen |
| smart SILENO life (with LONA)      | 19701-60, 19702-60, 19703-66, 19704-60     | 53988              | 1st gen |
| smart SILENO pro                   | 19802-20, 19802-22                         | 488                | 2nd gen |
| smart SILENO max                   | 19901-22                                   | 488                | 2nd gen |
| smart SILENO free                  | 19921-22, 19922-22, 19923-22               | 488                | 2nd gen |
| Flymo UltraLife                    | 970620501, 970620701, 970715101, 970715201 | 488                | 2nd gen |

## Installation

```txt
pip install gardena-smart-local-api
```

## Using the Library

Have a look at our [example code][examples].

You can run the examples from within the repository as follows:

```txt
uv sync --group examples
uv run gardena_smart_local_api/examples/irrigation.py --help
```

[examples]: https://github.com/cloudless-garden/gardena-smart-local-api/tree/main/gardena_smart_local_api/examples

## Projects Using the Gateway's Local API

These projects control the devices through the gateway's local WebSocket API.
Some of them are built on this Python library, others bring their own implementation.

| Platform       | Integration Library              | Project                                  |
| -------------- | -------------------------------- | ---------------------------------------- |
| Home Assistant | gardena-smart-local-api (Python) | [ha-gardena-smart-local-preview][ha]     |
| ioBroker       | own implementation (TypeScript)  | [ioBroker.gardena-smart][iobroker]       |
| openHAB        | own implementation (Java)        | [openhab-gardena-local-binding][openhab] |

[ha]: https://github.com/cloudless-garden/ha-gardena-smart-local-preview
[iobroker]: https://github.com/Schimi1983/ioBroker.gardena-smart
[openhab]: https://github.com/Larsen-Locke/openhab-gardena-local-binding

## PRs welcome!

But, read [CONTRIBUTING.md][contributing] first!

[contributing]: https://github.com/cloudless-garden/gardena-smart-local-api/blob/main/CONTRIBUTING.md
