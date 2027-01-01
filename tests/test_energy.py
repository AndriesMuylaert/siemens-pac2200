"""Offline regression tests using stdlib only; HA boundaries are lightweight stubs."""
import importlib.util
import math
from pathlib import Path
import struct
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch


ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "siemens_pac2200"


class CoordinatorStub:
    def __init__(self, *args, **kwargs):
        self.data = None


class EntityStub:
    def __init__(self, coordinator):
        self.coordinator = coordinator


class UpdateFailed(Exception):
    pass


def load_modules():
    """Load real integration code without requiring or initializing HA."""
    stubs = {}
    definitions = {
        "homeassistant.core": {"HomeAssistant": object},
        "homeassistant.config_entries": {"ConfigEntry": object},
        "homeassistant.const": {"CONF_HOST": "host", "CONF_PORT": "port"},
        "homeassistant.helpers.device_registry": {"DeviceInfo": dict},
        "homeassistant.helpers.entity_platform": {"AddEntitiesCallback": object},
        "homeassistant.helpers.update_coordinator": {
            "DataUpdateCoordinator": CoordinatorStub,
            "CoordinatorEntity": EntityStub,
            "UpdateFailed": UpdateFailed,
        },
        "homeassistant.components.sensor": {
            "SensorEntity": type("SensorEntity", (), {}),
            "SensorDeviceClass": SimpleNamespace(**{
                name.upper(): name for name in (
                    "voltage", "current", "power", "apparent_power", "reactive_power",
                    "power_factor", "frequency", "energy"
                )
            }),
            "SensorStateClass": SimpleNamespace(
                MEASUREMENT="measurement", TOTAL_INCREASING="total_increasing", TOTAL="total"
            ),
        },
    }
    for name, attributes in definitions.items():
        stubs[name] = ModuleType(name)
        stubs[name].__dict__.update(attributes)
    package = ModuleType("pac_test")
    package.__path__ = [str(ROOT)]
    stubs["pac_test"] = package
    modules = []
    with patch.dict(sys.modules, stubs):
        for name in ("const", "coordinator", "sensor"):
            spec = importlib.util.spec_from_file_location(f"pac_test.{name}", ROOT / f"{name}.py")
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            modules.append(module)
    return modules


const, coordinator, sensor = load_modules()


def words(value):
    return list(struct.unpack(">HHHH", struct.pack(">d", value)))


def response(registers):
    return SimpleNamespace(registers=registers, isError=lambda: False)


class DecodeTests(unittest.TestCase):
    def test_known_big_endian_words(self):
        self.assertEqual(coordinator._decode_float64([0x4090, 0, 0, 0]), 1024.0)
        self.assertEqual(coordinator._decode_float64(words(123456789.125)), 123456789.125)
        self.assertEqual(coordinator._decode_float64([0, 0, 0, 0]), 0)

    def test_invalid_counters(self):
        for value in (math.nan, math.inf, -math.inf, -1.0):
            with self.subTest(value=value), self.assertRaises(ValueError):
                coordinator._decode_float64(words(value))
        for registers in ([], [0] * 3, [0] * 5, [-1, 0, 0, 0],
                          [65536, 0, 0, 0], [1.0, 0, 0, 0], [True, 0, 0, 0]):
            with self.subTest(registers=registers), self.assertRaises(ValueError):
                coordinator._decode_float64(registers)


class PollTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.overrides = {}
        self.client = SimpleNamespace(
            connected=True, close=lambda: None,
            read_holding_registers=AsyncMock(side_effect=self.read),
        )
        self.subject = coordinator.PAC2200Coordinator(None, "offline", 502, 1, 0, 10)
        self.subject._get_client = AsyncMock(return_value=self.client)
        self.subject._slave_kwargs = {"device_id": 1}

    async def read(self, address, count, **kwargs):
        self.assertEqual(kwargs, {"device_id": 1})
        self.assertEqual(count, 4 if address >= 801 else 2)
        if address in self.overrides:
            result = self.overrides[address]
            if isinstance(result, Exception):
                raise result
            return result
        if address < 801:
            return response([0x4366, 0])  # 230.0 float32
        return response(words({801: 123456.125, 805: 2000.0, 809: 5000.0, 813: 250.0}[address]))

    async def test_totals_and_existing_readings(self):
        data = await self.subject._async_update_data()
        self.assertEqual(data["EIMPORT"], 125.456125)
        self.assertEqual(data["EEXPORT"], 5.25)
        self.assertEqual(data["EIMPORT_T1"], 123.456125)
        self.assertEqual(data["EIMPORT_T2"], 2.0)
        self.assertEqual(data["EEXPORT_T1"], 5.0)
        self.assertEqual(data["EEXPORT_T2"], 0.25)
        self.assertEqual(len(data), 35)
        # The tariff sensors reuse the reads of the totals: still 29 + 4 requests.
        self.assertEqual(self.client.read_holding_registers.await_count, 33)
        for _, uid, *_ in const.SENSOR_DEFINITIONS:
            self.assertEqual(data[uid], 230.0)

    async def test_bad_tariff_never_publishes_partial_or_stale_total(self):
        failures = [
            response(words(math.nan)), response(words(math.inf)), response(words(-1)),
            response([0, 0]), response(None), None,
            SimpleNamespace(isError=lambda: True), TimeoutError("offline"),
        ]
        for address in (801, 805, 809, 813):
            for failure in failures:
                with self.subTest(address=address, failure=failure):
                    self.overrides = {address: failure}
                    self.subject.data = {"EIMPORT": 999, "EEXPORT": 999}
                    with self.assertLogs(coordinator.__name__, level="WARNING"):
                        data = await self.subject._async_update_data()
                    bad, good = ("EIMPORT", "EEXPORT") if address < 809 else ("EEXPORT", "EIMPORT")
                    self.assertIsNone(data[bad])
                    self.assertIsNotNone(data[good])
                    tariff_uid = {801: "EIMPORT_T1", 805: "EIMPORT_T2",
                                  809: "EEXPORT_T1", 813: "EEXPORT_T2"}[address]
                    partner_uid = {801: "EIMPORT_T2", 805: "EIMPORT_T1",
                                   809: "EEXPORT_T2", 813: "EEXPORT_T1"}[address]
                    self.assertIsNone(data[tariff_uid])
                    self.assertIsNotNone(data[partner_uid])
        self.overrides = {}
        self.assertEqual((await self.subject._async_update_data())["EIMPORT"], 125.456125)

    async def test_zero_is_valid_and_overflow_is_not(self):
        self.overrides = {address: response(words(0)) for address in (801, 805)}
        self.assertEqual((await self.subject._async_update_data())["EIMPORT"], 0)
        self.overrides = {address: response(words(1.7e308)) for address in (801, 805)}
        with self.assertLogs(coordinator.__name__, level="WARNING"):
            self.assertIsNone((await self.subject._async_update_data())["EIMPORT"])

    async def test_connection_failure(self):
        self.subject._get_client.side_effect = OSError("offline")
        with self.assertRaises(UpdateFailed):
            await self.subject._async_update_data()

    async def test_entity_setup_metadata_ids_and_unknown(self):
        self.subject.data = await self.subject._async_update_data()
        entry = SimpleNamespace(entry_id="existing-entry", data={"host": "offline", "port": 502})
        hass = SimpleNamespace(data={const.DOMAIN: {entry.entry_id: self.subject}})
        entities = []
        await sensor.async_setup_entry(hass, entry, entities.extend)
        self.assertEqual(len(entities), 35)
        self.assertEqual(const.DOMAIN, "siemens_pac2200")
        definitions = (const.SENSOR_DEFINITIONS + const.ENERGY_SENSOR_DEFINITIONS
                       + const.TARIFF_SENSOR_DEFINITIONS)
        for entity, definition in zip(entities, definitions, strict=True):
            self.assertEqual(entity._attr_unique_id, f"existing-entry_{definition[1]}")
            self.assertEqual(entity._attr_name, definition[0])
        by_uid = {entity._uid_suffix: entity for entity in entities}
        for uid in ("EIMPORT", "EEXPORT", "EIMPORT_T1", "EIMPORT_T2", "EEXPORT_T1", "EEXPORT_T2"):
            entity = by_uid[uid]
            self.assertEqual(entity._attr_native_unit_of_measurement, "kWh")
            self.assertEqual(entity._attr_device_class, "energy")
            self.assertEqual(entity._attr_state_class, "total_increasing")
        self.assertEqual(by_uid["EEXPORT_T2"].native_value, 0.25)
        imported = by_uid["EIMPORT"]
        self.assertEqual(imported.native_value, 125.456125)
        for data in ({"EIMPORT": None}, {}, None):
            self.subject.data = data
            self.assertIsNone(imported.native_value)


if __name__ == "__main__":
    unittest.main()
