"""Offline tests for connection handling; stdlib only, HA and pymodbus are stubbed."""
import struct
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

from test_energy import CoordinatorStub, UpdateFailed, const, coordinator


class FakeClient:
    """Mimics pymodbus: a failed connect() returns without raising."""

    instances = []
    reachable = True
    drop_after = None
    modbus_error = False

    def __init__(self, **kwargs):
        self.connected = False
        self.closed = False
        self.reads = 0
        FakeClient.instances.append(self)

    async def connect(self):
        self.connected = self.reachable
        return self.connected

    def close(self):
        self.connected = False
        self.closed = True

    async def read_holding_registers(self, address, count, **kwargs):
        self.reads += 1
        if self.drop_after is not None and self.reads > self.drop_after:
            self.connected = False
            raise ConnectionError("dropped")
        raw = struct.pack(">f" if count == 2 else ">d", 1000.0)
        registers = list(struct.unpack(f">{count}H", raw))
        return SimpleNamespace(registers=registers, isError=lambda: self.modbus_error)


class ConnectionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        FakeClient.instances = []
        root, client = ModuleType("pymodbus"), ModuleType("pymodbus.client")
        root.FramerType = SimpleNamespace(SOCKET="socket")
        client.AsyncModbusTcpClient = FakeClient
        modules = patch.dict(sys.modules, {"pymodbus": root, "pymodbus.client": client})
        modules.start()
        self.addCleanup(modules.stop)
        self.subject = coordinator.PAC2200Coordinator(None, "meter", 502, 1, 0, 10)
        self.subject._slave_kwargs = {"device_id": 1}

    async def assert_update_fails(self):
        with self.assertRaises(UpdateFailed):
            await self.subject._async_update_data()
        self.assertIsNone(self.subject._client)
        self.assertTrue(all(client.closed for client in FakeClient.instances))

    async def test_failed_connect_fails_poll_without_reading(self):
        with patch.object(FakeClient, "reachable", False):
            await self.assert_update_fails()
        self.assertEqual(FakeClient.instances[0].reads, 0)

    async def test_lost_connection_stops_poll_then_recovers(self):
        for reads in (3, len(const.SENSOR_DEFINITIONS) + 1):
            with self.subTest(reads=reads):
                FakeClient.instances = []
                with patch.object(FakeClient, "drop_after", reads):
                    await self.assert_update_fails()
                self.assertEqual(FakeClient.instances[0].reads, reads + 1)
                data = await self.subject._async_update_data()
                self.assertEqual(data["VL1N"], 1000.0)
                self.assertEqual(data["EIMPORT"], 2.0)
                self.assertEqual(len(FakeClient.instances), 2)
                self.subject._close_client()

    async def test_no_readable_values_fails_poll(self):
        with patch.object(FakeClient, "modbus_error", True):
            with self.assertLogs(coordinator.__name__, level="WARNING"):
                await self.assert_update_fails()

    async def test_connection_is_reused_and_closed_on_shutdown(self):
        await self.subject._async_update_data()
        await self.subject._async_update_data()
        self.assertEqual(len(FakeClient.instances), 1)
        with patch.object(CoordinatorStub, "async_shutdown", AsyncMock(), create=True) as base:
            await self.subject.async_shutdown()
            await self.subject.async_shutdown()
        self.assertEqual(base.await_count, 2)
        self.assertTrue(FakeClient.instances[0].closed)


if __name__ == "__main__":
    unittest.main()
