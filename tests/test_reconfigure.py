"""Offline tests for the reconfigure step; HA and voluptuous are lightweight stubs."""
import importlib.util
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import AsyncMock, MagicMock, patch


ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "siemens_pac2200"


class ConfigFlowStub:
    """Just enough of homeassistant.config_entries.ConfigFlow."""

    def __init_subclass__(cls, **kwargs):
        pass

    def async_show_form(self, **kwargs):
        return {"type": "form", **kwargs}

    def async_abort(self, reason):
        return {"type": "abort", "reason": reason}

    def _async_current_entries(self, include_ignore=True):
        return self.hass.config_entries.entries


def load_config_flow(device_registry):
    passthrough = lambda *args, **kwargs: (args[0] if args else None)  # noqa: E731
    definitions = {
        "voluptuous": {"Schema": passthrough, "Required": lambda key, default=None: key},
        "homeassistant": {},
        "homeassistant.config_entries": {
            "ConfigFlow": ConfigFlowStub, "OptionsFlow": object, "ConfigEntry": object,
        },
        "homeassistant.const": {"CONF_HOST": "host", "CONF_PORT": "port"},
        "homeassistant.core": {"callback": lambda func: func},
        "homeassistant.helpers": {},
        "homeassistant.helpers.device_registry": {"async_get": lambda hass: device_registry},
        "homeassistant.helpers.selector": {
            name: passthrough for name in (
                "NumberSelector", "NumberSelectorConfig", "TextSelector", "TextSelectorConfig",
            )
        } | {
            "NumberSelectorMode": SimpleNamespace(BOX="box"),
            "TextSelectorType": SimpleNamespace(TEXT="text"),
        },
    }
    stubs = {}
    for name, attributes in definitions.items():
        stubs[name] = ModuleType(name)
        stubs[name].__dict__.update(attributes)
    stubs["homeassistant"].config_entries = stubs["homeassistant.config_entries"]
    stubs["homeassistant.helpers"].device_registry = stubs["homeassistant.helpers.device_registry"]
    package = ModuleType("pac_cf_test")
    package.__path__ = [str(ROOT)]
    stubs["pac_cf_test"] = package
    with patch.dict(sys.modules, stubs):
        for name in ("const", "config_flow"):
            spec = importlib.util.spec_from_file_location(f"pac_cf_test.{name}", ROOT / f"{name}.py")
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
    return module


class ReconfigureTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.device = SimpleNamespace(id="device-1")
        self.device_registry = MagicMock()
        self.device_registry.async_get_device.return_value = self.device
        self.config_flow = load_config_flow(self.device_registry)
        self.entry = SimpleNamespace(
            entry_id="entry-1", unique_id="10.0.0.5:502:1",
            data={"host": "10.0.0.5", "port": 502, "slave": 1, "delay": 2, "scan_interval": 10},
        )
        self.other = SimpleNamespace(entry_id="entry-2", unique_id="10.0.0.9:502:3", data={})
        self.config_entries = MagicMock()
        self.config_entries.entries = [self.entry, self.other]
        self.config_entries.async_get_entry.return_value = self.entry
        self.config_entries.async_reload = AsyncMock()
        self.flow = self.config_flow.PAC2200ConfigFlow()
        self.flow.hass = SimpleNamespace(config_entries=self.config_entries)
        self.flow.context = {"entry_id": "entry-1", "source": "reconfigure"}

    async def test_form_is_prefilled_with_current_connection(self):
        result = await self.flow.async_step_reconfigure()
        self.assertEqual(result["type"], "form")
        self.assertEqual(result["step_id"], "reconfigure")
        self.assertEqual(result["errors"], {})

    async def test_change_unit_id_keeps_entry_and_device(self):
        with patch.object(self.config_flow, "_async_try_connect", AsyncMock(return_value=None)):
            result = await self.flow.async_step_reconfigure(
                {"host": " 10.0.0.5 ", "port": 502, "slave": 7}
            )
        self.assertEqual(result, {"type": "abort", "reason": "reconfigure_successful"})
        kwargs = self.config_entries.async_update_entry.call_args.kwargs
        self.assertEqual(kwargs["unique_id"], "10.0.0.5:502:7")
        self.assertEqual(kwargs["data"]["slave"], 7)
        self.assertEqual(kwargs["data"]["delay"], 2)          # other settings kept
        self.assertEqual(kwargs["data"]["scan_interval"], 10)
        # Same host and port: the device keeps its identifier.
        self.device_registry.async_update_device.assert_not_called()
        self.config_entries.async_reload.assert_awaited_once_with("entry-1")

    async def test_change_host_moves_the_existing_device(self):
        with patch.object(self.config_flow, "_async_try_connect", AsyncMock(return_value=None)):
            await self.flow.async_step_reconfigure({"host": "10.0.0.6", "port": 5020, "slave": 1})
        self.device_registry.async_get_device.assert_called_with(
            identifiers={("siemens_pac2200", "10.0.0.5:502")}
        )
        kwargs = self.device_registry.async_update_device.call_args.kwargs
        self.assertEqual(kwargs["new_identifiers"], {("siemens_pac2200", "10.0.0.6:5020")})
        self.assertEqual(kwargs["configuration_url"], "http://10.0.0.6")

    async def test_duplicate_of_another_entry_is_refused(self):
        with patch.object(self.config_flow, "_async_try_connect", AsyncMock(return_value=None)):
            result = await self.flow.async_step_reconfigure(
                {"host": "10.0.0.9", "port": 502, "slave": 3}
            )
        self.assertEqual(result["errors"], {"base": "already_configured"})
        self.config_entries.async_update_entry.assert_not_called()

    async def test_unreachable_device_changes_nothing(self):
        with patch.object(self.config_flow, "_async_try_connect",
                          AsyncMock(return_value="cannot_connect")):
            result = await self.flow.async_step_reconfigure(
                {"host": "10.0.0.99", "port": 502, "slave": 1}
            )
        self.assertEqual(result["errors"], {"base": "cannot_connect"})
        self.config_entries.async_update_entry.assert_not_called()
        self.device_registry.async_update_device.assert_not_called()


if __name__ == "__main__":
    unittest.main()
