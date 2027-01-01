# Siemens PAC2200 – Home Assistant Integration

**English** | [Deutsch](README.de.md)

[![Open your Home Assistant instance and add this repository to HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=AndriesMuylaert&repository=siemens-pac2200&category=integration)

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Custom%20Integration-blue.svg?style=for-the-badge&logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-Andries%20Muylaert-ffdd00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://www.buymeacoffee.com/AndriesMuylaert)

> **This integration was made possible with the help of [Claude](https://claude.ai) from Anthropic.**

A HACS custom integration for the **Siemens SENTRON PAC2200** power meter using Modbus TCP.

> *Siemens* and *SENTRON* are trademarks or registered trademarks of Siemens AG. This integration is an independent project and is not affiliated with or endorsed by Siemens. Use it at your own risk.

## Features

| Measurement | HA Platform | Unit | Description |
|---|---|---|---|
| **Voltage L-N** | `sensor` | V | Per-phase voltages VL1-N, VL2-N, VL3-N |
| **Voltage L-L** | `sensor` | V | Line-to-line voltages VL1-L2, VL2-L3, VL3-L1 |
| **Current** | `sensor` | A | Per-phase currents L1, L2, L3 |
| **Active Power** | `sensor` | W | Per-phase and total active power |
| **Reactive Power** | `sensor` | var | Per-phase and total reactive power |
| **Apparent Power** | `sensor` | VA | Per-phase and total apparent power |
| **Power Factor** | `sensor` | – | Per-phase and total power factor |
| **Frequency** | `sensor` | Hz | Grid frequency |
| **Average Voltage** | `sensor` | V | Average L-N and L-L voltages |
| **Average Current** | `sensor` | A | Average current across all phases |
| **Imported Energy** | `sensor` | kWh | Native cumulative import, tariff 1 + tariff 2 |
| **Exported Energy** | `sensor` | kWh | Native cumulative export, tariff 1 + tariff 2 |
| **Energy per tariff** | `sensor` | kWh | Import and export, tariff 1 and tariff 2 separately |

35 sensor entities in total, all updated at a configurable scan interval.

## Requirements

- Home Assistant **Core 2026.3+**
- Siemens SENTRON **PAC2200** with Modbus TCP enabled
- Python package: `pymodbus>=3.6.9` (uses HA's already-installed version, currently 3.11.2)

## Installation via HACS

### One-click installation

Click the button below:

[![Open your Home Assistant instance and add this repository to HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=AndriesMuylaert&repository=siemens-pac2200&category=integration)

Then install **Siemens PAC2200** from HACS and restart Home Assistant.

### Manual HACS installation

1. Open HACS → **Integrations** → ⋮ menu → *Custom repositories*
2. Add `https://github.com/AndriesMuylaert/siemens-pac2200` as **Integration**
3. Search for *Siemens PAC2200* and install
4. Restart Home Assistant

## Configuration

Go to **Settings → Devices & Services → Add Integration** and search for *Siemens PAC2200*.

| Setting | Default | Range | Description |
|---|---|---|---|
| Modbus IP Address | *(empty)* | any IPv4 | IP address of the PAC2200 |
| Modbus Port | `502` | 1–65535 | TCP port (PAC2200 default: 502) |
| Slave ID | `1` | 1–247 | Modbus slave/unit ID |
| Connection Delay | `2` s | 0–30 s | Wait after connecting before first read |
| Scan Interval | `10` s | 5–3600 s | Poll frequency |

Delay and scan interval can be changed later via **Configure** in the integration card. To change the IP address, port or unit ID, open the integration card, click **⋮** and choose **Reconfigure**; the sensors and their history are kept.

## Modbus Register Map

All registers are **Holding Registers**, communicated over **Modbus TCP** (framer: socket).
The instantaneous measurements below use **float32** (2 registers each).
Addresses are passed directly as Modbus offsets, without subtracting one.

| Sensor | Address | Unit | Device Class |
|---|---|---|---|
| Voltage VL1-N | 1 | V | voltage |
| Voltage VL2-N | 3 | V | voltage |
| Voltage VL3-N | 5 | V | voltage |
| Voltage VL1-L2 | 7 | V | voltage |
| Voltage VL2-L3 | 9 | V | voltage |
| Voltage VL3-L1 | 11 | V | voltage |
| Current L1 | 13 | A | current |
| Current L2 | 15 | A | current |
| Current L3 | 17 | A | current |
| Apparent Power L1 | 19 | VA | apparent_power |
| Apparent Power L2 | 21 | VA | apparent_power |
| Apparent Power L3 | 23 | VA | apparent_power |
| Active Power L1 | 25 | W | power |
| Active Power L2 | 27 | W | power |
| Active Power L3 | 29 | W | power |
| Reactive Power L1 | 31 | var | reactive_power |
| Reactive Power L2 | 33 | var | reactive_power |
| Reactive Power L3 | 35 | var | reactive_power |
| Power Factor L1 | 37 | – | power_factor |
| Power Factor L2 | 39 | – | power_factor |
| Power Factor L3 | 41 | – | power_factor |
| Frequency | 55 | Hz | frequency |
| Average Voltage L-N | 57 | V | voltage |
| Average Voltage L-L | 59 | V | voltage |
| Average Current | 61 | A | current |
| Total Apparent Power | 63 | VA | apparent_power |
| Total Active Power | 65 | W | power |
| Total Reactive Power | 67 | var | reactive_power |
| Total Power Factor | 69 | – | power_factor |

### Native cumulative energy

| Meter counter | Holding register offset | Type | Raw unit |
|---|---|---|---|
| Imported active energy, tariff 1 | 801 | Float64, 4 registers | Wh |
| Imported active energy, tariff 2 | 805 | Float64, 4 registers | Wh |
| Exported active energy, tariff 1 | 809 | Float64, 4 registers | Wh |
| Exported active energy, tariff 2 | 813 | Float64, 4 registers | Wh |

Counters use big-endian bytes and high word first. The integration exposes:

- **Grid Total Imported Energy** (`EIMPORT` unique-ID suffix): `(801 + 805) / 1000` kWh.
- **Grid Total Exported Energy** (`EEXPORT` unique-ID suffix): `(809 + 813) / 1000` kWh.
- **Grid Imported Energy Tariff 1 / 2** (`EIMPORT_T1`, `EIMPORT_T2`) and **Grid Exported Energy Tariff 1 / 2** (`EEXPORT_T1`, `EEXPORT_T2`): each counter on its own, in kWh.

Here the sums refer to decoded counter values, not register addresses. All six sensors
have device class `energy` and state class `total_increasing`, suitable for selection
as grid consumption and return-to-grid respectively in HA's Energy dashboard.
Actual entity IDs depend on HA's entity registry; the suffixes above are not entity IDs.
Each counter is read once per poll; the totals are the sums of the same readings. No power-integration helpers are created.

#### Limitations and failure handling

- These are the meter's cumulative counters, not energy integrated from instantaneous
  power by HA. Their initial baseline includes the meter's existing history, including
  any history recorded before an L1 polarity/wiring correction. This integration does
  **not** repair that history, subtract a baseline, or correct meter wiring/sign errors.
- Each total requires both tariff readings from the current poll. A Modbus error,
  missing/malformed reading, negative value, NaN, infinity, or nonfinite sum makes
  that total unknown (`None`); no zero, partial total, or cached prior total is substituted.
  If the connection fails or drops during a poll, all sensors are unavailable until the
  next successful poll. Genuine zero counters are valid.
- Tariffs are read sequentially, not as an atomic meter snapshot. Four additional
  Modbus requests are made per successful poll. Meter/firmware support for these offsets
  must be verified on the target device; no live hardware validation is claimed here.
- Counter decreases are passed through. HA's `total_increasing` semantics interpret
  decreases as resets; meter resets or reconfiguration can therefore affect statistics.
- Native counter precision is retained; the entity's suggested display precision is
  two decimal places. Existing instantaneous sensors retain their previous rounding.
- Adding these sensors does not migrate or correct existing Energy dashboard statistics.
  Avoid counting the same energy twice by selecting both old helpers and these sensors.

## Offline tests

From the repository root, using Python's standard library only:

```sh
python3 -m unittest discover -s tests -v
```

Tests exercise real decoding, polling and entity setup code with lightweight HA stubs
and mocked Modbus responses. They require neither installed Home Assistant/pymodbus
nor a meter connection, and do not replace a live HA compatibility test.

## PAC2200 Modbus Setup

1. On the PAC2200 front panel or via its web interface: enable **Modbus TCP** under the communication settings
2. Note the IP address and port (default **502**)
3. Set the slave ID if needed (default **1**)

## HACS Icon Note

The icon displayed in HACS is fetched directly from GitHub. It will appear once the repository is pushed to GitHub — local installations will show "icon not available" in HACS until then.

## Credits

**Author:** [Andries Muylaert](https://github.com/AndriesMuylaert)

**Contributors:**

- [bauffman](https://github.com/bauffman) – native grid import and export energy counters (v1.1.0)
- [DrLippe](https://github.com/DrLippe) – Modbus connection handling improvements (v1.1.1), energy sensors per tariff (v1.2.0)

This integration was made possible with the help of **[Claude](https://claude.ai)** from [Anthropic](https://www.anthropic.com).

## Support

Do you enjoy this project? You can support me by buying me a coffee ☕ Scan the QR code or click it. Thank you!

[![QR code to buy Andries Muylaert a coffee](docs/buymeacoffee-qr.png)](https://www.buymeacoffee.com/AndriesMuylaert)

---

*© Andries Muylaert – MIT License*
