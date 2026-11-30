# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
import re
import textwrap

import pytest
from fakes import FakeClient, FakeMessageEvent

from haikx.database.backends import SQLiteDB
from haikx.database.namespaces import PluginStore
from haikx.extensions import manager as manager_mod
from haikx.extensions.docs import render
from haikx.extensions.manager import PluginError, PluginManager
from haikx.extensions.manifest import ManifestError, collect_commands, read_manifest, scan_capabilities, version_at_least

GOOD = textwrap.dedent(
    '''
    """Says hello."""
    from haikx.commands.decorators import haikx_cmd

    __plugin__ = {
        "name": "{name}",
        "version": "{version}",
        "category": "messaging",
        "description": "یک افزونهٔ نمونه",
        "permissions": {perms},
        "requires": {requires},
        "min_haikx": "{min_haikx}",
        "config": {"greeting": {"type": "str", "default": "سلام"}, "times": {"type": "int", "default": 1}},
        "update_url": "https://example.org/{name}.py",
    }

    SETUP_CALLS = []


    @haikx_cmd(pattern="{name}$")
    async def hello(event):
        await event.eor("hello")


    def setup(ctx):
        SETUP_CALLS.append(ctx.name)
        ctx.store.set("ready", True)
    {extra}
    '''
)


def plugin_source(name="hello", version="1.0.0", perms=(), requires=(), min_haikx="1.0", extra=""):
    text = GOOD
    for key, value in (("{name}", name), ("{version}", version), ("{perms}", repr(list(perms))),
                       ("{requires}", repr(list(requires))), ("{min_haikx}", min_haikx), ("{extra}", extra)):
        text = text.replace(key, value)
    return text.encode()


@pytest.fixture
def env(tmp_path, runtime):
    db = SQLiteDB(":memory:")
    remote: dict[str, bytes] = {}

    async def fetch(url):
        if url not in remote:
            raise PluginError("not found")
        return remote[url]

    def make():
        return PluginManager(db, clients=[runtime.user_client, runtime.asst], builtin_dir=tmp_path / "none",
                             external_dir=tmp_path / "ext", fetch=fetch)

    mgr = make()
    mgr.discover()
    return mgr, make, remote, runtime


def handler_count(client):
    return len(client.list_event_handlers())


async def test_install_is_disabled_until_approved(env):
    mgr, _, _, rt = env
    manifest, caps = await mgr.install(plugin_source(), "hello.py")
    assert manifest.name == "hello" and caps.get("network") is None
    assert not mgr.is_enabled("hello")
    with pytest.raises(PluginError):
        await mgr.load("hello")
    before = handler_count(rt.user_client)
    record = await mgr.approve("hello")
    assert record.loaded and handler_count(rt.user_client) > before
    assert record.module.SETUP_CALLS == ["hello"]
    assert PluginStore(mgr.db, "hello").get("ready") is True
    await mgr.unload("hello")
    assert handler_count(rt.user_client) == before


async def test_state_survives_restart(env):
    mgr, make, _, rt = env
    await mgr.install(plugin_source(perms=["network"], extra="import aiohttp"), "hello.py")
    await mgr.approve("hello")
    await mgr.unload("hello")
    fresh = make()
    results = await fresh.load_all()
    assert results == {"hello": None}
    assert fresh.granted("hello") == ["network"]
    await fresh.unload("hello")


async def test_undeclared_capability_blocks_loading(env):
    mgr, *_ = env
    await mgr.install(plugin_source(extra="import subprocess"), "hello.py")
    problems = mgr.check("hello")
    assert any("shell" in p for p in problems)
    with pytest.raises(PluginError):
        await mgr.approve("hello")


async def test_ungranted_permission_blocks_loading(env):
    mgr, *_ = env
    await mgr.install(plugin_source(perms=["network"], extra="import aiohttp"), "hello.py")
    assert any("network" in p for p in mgr.check("hello"))
    mgr.grant("hello", ["network"])
    assert mgr.check("hello") == []
    with pytest.raises(PluginError):
        mgr.grant("hello", ["shell"])


async def test_modified_file_needs_reapproval(env):
    mgr, *_ = env
    await mgr.install(plugin_source(), "hello.py")
    await mgr.approve("hello")
    await mgr.unload("hello")
    path = mgr.external_dir / "hello.py"
    path.write_bytes(path.read_bytes() + b"\nX = 1\n")
    assert any("تغییر" in p for p in mgr.check("hello"))


async def test_dependencies_and_order(env):
    mgr, *_ = env
    await mgr.install(plugin_source(name="base"), "base.py")
    await mgr.install(plugin_source(name="child", requires=["base"]), "child.py")
    assert any("base" in p for p in mgr.check("child"))
    assert mgr.load_order(["child", "base"]) == ["base", "child"]
    await mgr.approve("base")
    await mgr.approve("child")
    with pytest.raises(PluginError):
        await mgr.unload("base")
    await mgr.unload("child")
    await mgr.unload("base")


async def test_dependency_cycle_detected(env):
    mgr, *_ = env
    await mgr.install(plugin_source(name="one", requires=["two"]), "one.py")
    await mgr.install(plugin_source(name="two", requires=["one"]), "two.py")
    with pytest.raises(PluginError):
        mgr.load_order(["one"])


async def test_missing_python_package_reported(env):
    mgr, *_ = env
    src = plugin_source().replace(b'"min_haikx"', b'"dependencies": ["surely_not_installed_pkg"], "min_haikx"')
    await mgr.install(src, "hello.py")
    assert any("surely_not_installed_pkg" in p for p in mgr.check("hello"))


async def test_incompatible_version(env):
    mgr, *_ = env
    await mgr.install(plugin_source(min_haikx="99.0"), "hello.py")
    assert any("99.0" in p for p in mgr.check("hello"))
    assert version_at_least("3.0.0", "3.0") and not version_at_least("2.9", "3.0.0")


async def test_import_error_is_isolated(env):
    mgr, _, _, rt = env
    await mgr.install(plugin_source(name="broken", extra="raise RuntimeError('boom')"), "broken.py")
    await mgr.install(plugin_source(name="fine"), "fine.py")
    mgr.grant("broken", [])
    mgr.grant("fine", [])
    mgr._save_state("broken", enabled=True)
    mgr._save_state("fine", enabled=True)
    before = handler_count(rt.user_client)
    results = await mgr.load_all()
    assert "boom" in results["broken"] and results["fine"] is None
    assert handler_count(rt.user_client) == before + 1
    assert mgr.records["broken"].failures == 1
    await mgr.unload("fine")


async def test_config_validation(env):
    mgr, *_ = env
    await mgr.install(plugin_source(), "hello.py")
    assert mgr.get_config("hello") == {"greeting": "سلام", "times": 1}
    assert mgr.set_config("hello", "times", "3") == 3
    assert mgr.get_config("hello", "times") == 3
    with pytest.raises(PluginError):
        mgr.set_config("hello", "times", "many")
    with pytest.raises(PluginError):
        mgr.set_config("hello", "missing", "x")


async def test_updates(env):
    mgr, _, remote, _ = env
    await mgr.install(plugin_source(), "hello.py", source="https://example.org/hello.py")
    await mgr.approve("hello")
    remote["https://example.org/hello.py"] = plugin_source()
    assert (await mgr.check_updates())["hello"]["status"] == "current"
    remote["https://example.org/hello.py"] = plugin_source(version="1.1.0")
    assert (await mgr.check_updates())["hello"] == {"status": "available", "version": "1.1.0", "current": "1.0.0"}
    manifest, new_perms = await mgr.update("hello")
    assert manifest.version == "1.1.0" and new_perms == [] and mgr.records["hello"].loaded
    remote["https://example.org/hello.py"] = plugin_source(version="1.2.0", perms=["network"], extra="import aiohttp")
    manifest, new_perms = await mgr.update("hello")
    assert new_perms == ["network"] and not mgr.records["hello"].loaded
    await mgr.approve("hello")
    await mgr.unload("hello")


async def test_install_rejects_bad_files(env):
    mgr, *_ = env
    with pytest.raises(PluginError):
        await mgr.install(b"x = 1\n", "plain.py")
    with pytest.raises(PluginError):
        await mgr.install(plugin_source(), "other_name.py")
    with pytest.raises(PluginError):
        await mgr.install(b"def broken(:\n", "bad.py")
    with pytest.raises(PluginError):
        await mgr.install_from_url("http://example.org/hello.py")


async def test_remove_and_purge(env):
    mgr, *_ = env
    await mgr.install(plugin_source(), "hello.py")
    await mgr.approve("hello")
    await mgr.remove("hello", purge_data=True)
    assert not (mgr.external_dir / "hello.py").exists()
    assert PluginStore(mgr.db, "hello").keys() == []
    assert "hello" not in mgr.records


def test_manifest_validation(tmp_path):
    bad = tmp_path / "bad.py"
    bad.write_text('__plugin__ = {"name": "Bad Name"}\n')
    with pytest.raises(ManifestError):
        read_manifest(bad, builtin=False)
    bad.write_text('__plugin__ = {"name": "bad", "permissions": ["root"]}\n')
    with pytest.raises(ManifestError):
        read_manifest(bad, builtin=False)
    bad.write_text('__plugin__ = dict(name="bad")\n')
    with pytest.raises(ManifestError):
        read_manifest(bad, builtin=False)
    bad.write_text('__plugin__ = {"name": "bad", "update_url": "http://x"}\n')
    with pytest.raises(ManifestError):
        read_manifest(bad, builtin=False)


def test_capability_scan():
    caps = scan_capabilities(
        "import subprocess\nimport requests\nfrom haikx import kvdb\n"
        "eval('1')\nopen('f', 'w')\nimport shutil\nshutil.rmtree('x')\nx = client.session\n"
    )
    assert {"shell", "network", "database", "code_execution", "filesystem", "secrets"} <= set(caps)
    assert scan_capabilities("open('f')\nprint('hi')\n") == {}


def test_builtin_plugins_discovered(runtime):
    mgr = PluginManager(SQLiteDB(":memory:"), clients=[runtime.user_client, runtime.asst], external_dir="/nonexistent")
    records = mgr.discover()
    assert not mgr.discovery_errors
    assert len(records) >= 80
    assert records["pluginmanager"].manifest.category == "developer_tools"
    assert all(r.manifest.builtin for r in records.values())
    assert mgr.is_enabled("afk") and mgr.granted("afk")


async def test_builtin_load_unload(runtime):
    mgr = PluginManager(SQLiteDB(":memory:"), clients=[runtime.user_client, runtime.asst], external_dir="/nonexistent")
    mgr.discover()
    before = handler_count(runtime.user_client)
    record = await mgr.load("calculator")
    assert record.loaded and handler_count(runtime.user_client) > before
    await mgr.disable("calculator")
    assert handler_count(runtime.user_client) == before
    assert not mgr.is_enabled("calculator")
    with pytest.raises(PluginError):
        await mgr.remove("calculator")


def test_generated_docs(tmp_path):
    path = tmp_path / "hello.py"
    path.write_bytes(plugin_source(perms=["network"], extra="import aiohttp"))
    text = render(read_manifest(path, builtin=False), ".")
    assert "# افزونهٔ hello" in text and "`.hello`" in text
    assert "ارسال درخواست به اینترنت" in text and "| `times` | عدد صحیح | `1` |" in text
    assert collect_commands(path.read_text()) == ["hello$"]


async def test_plugin_command(env, monkeypatch):
    mgr, *_ = env
    monkeypatch.setattr(manager_mod, "_manager", mgr)
    from plugins.developer_tools import pluginmanager

    await mgr.install(plugin_source(), "hello.py")
    event = FakeMessageEvent(text=".plugin remove hello", client=FakeClient())
    event.pattern_match = re.match(r"\.plugin(?: (.*)|$)", event.text)
    await pluginmanager.plugin_command(event)
    assert "--yes" in event.edits[-1] and (mgr.external_dir / "hello.py").exists()

    event.text = ".plugin info hello"
    event.pattern_match = re.match(r"\.plugin(?: (.*)|$)", event.text)
    await pluginmanager.plugin_command(event)
    assert "hello" in event.edits[-1] and "1.0.0" in event.edits[-1]

    event.text = ".plugin remove hello --yes"
    event.pattern_match = re.match(r"\.plugin(?: (.*)|$)", event.text)
    await pluginmanager.plugin_command(event)
    assert not (mgr.external_dir / "hello.py").exists()

    event.text = ".plugin enable nothing_here"
    event.pattern_match = re.match(r"\.plugin(?: (.*)|$)", event.text)
    await pluginmanager.plugin_command(event)
    assert "nothing_here" in event.edits[-1]


async def test_documented_example_plugin(env):
    from pathlib import Path

    mgr, _, _, rt = env
    source = (Path(__file__).resolve().parent.parent / "documentation" / "examples" / "greeting.py").read_bytes()
    manifest, caps = await mgr.install(source, "greeting.py")
    assert manifest.name == "greeting" and caps == {}
    record = await mgr.approve("greeting")
    event = FakeMessageEvent(text=".greet علی", client=FakeClient())
    event.pattern_match = re.match(r"\.greet( (.*)|$)", event.text)
    await record.module.greet(event)
    assert event.edits[-1] == "سلام علی! این سلام شمارهٔ 1 است."
    mgr.set_config("greeting", "text", "درود")
    await record.module.greet(event)
    assert event.edits[-1] == "درود علی! این سلام شمارهٔ 2 است."
    await mgr.unload("greeting")
