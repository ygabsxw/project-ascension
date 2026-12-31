"""Offline release checks. Run with python3 tests/release.py from the project."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import tomllib
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import backup
import pack


def check_profiles():
    lock = pack.load_lock()
    servers = {}
    for profile in pack.PROFILES:
        selected = pack.select_profile(lock, profile)
        pack.build(selected, profile)
        checksum = pack.DIST / f"SHA256-{profile}.txt"
        first = checksum.read_bytes()
        pack.build(selected, profile)
        assert first == checksum.read_bytes(), "Build não determinístico"
        for row in first.decode().splitlines():
            digest, name = row.split("  ")
            assert hashlib.sha256((pack.DIST / name).read_bytes()).hexdigest() == digest
        base = pack.DIST / f"project-ascension-{selected['version']}"
        with ZipFile(str(base) + ".mrpack") as client, ZipFile(str(base) + "-server.zip") as server:
            for bundle in [server, client]:
                names = bundle.namelist()
                assert len(set(names)) == len(names) and bundle.testzip() is None
                assert not any(n.endswith((".jar", "eula.txt", ".log")) or "99_phase" in n for n in names)
            index = json.loads(client.read("modrinth.index.json"))
            assert index["versionId"] == selected["version"]
            assert index["dependencies"] == {k: lock["platform"][k] for k in ("minecraft", "neoforge")}
            mods = {"mods/" + m["filename"]: m for m in selected["mods"]}
            assert len(index["files"]) == len(mods)
            for entry in index["files"]:
                mod = mods.pop(entry["path"])
                assert entry["hashes"] == mod["hashes"] and entry["fileSize"] == mod["size"]
                assert entry["downloads"] == [mod["url"]]
                for side in pack.SIDES:
                    assert entry["env"][side] == ("required" if side in mod["sides"] else "unsupported")
            assert "c7m1mi73" in {m["project_id"] for m in pack.files_for(selected, "client")}, "Packet Fixer fora do cliente"
            assert "lfHFW1mp" in {m["project_id"] for m in pack.files_for(selected, "client")}, "JourneyMap fora do cliente"
            assert not any("xaero" in m["filename"].lower() for m in selected["mods"]), "Xaero de volta ao perfil"
            servers[profile] = json.loads(server.read("server-lock.json"))["mods"]
            assert servers[profile] == pack.files_for(selected, "server")
            assert "c7m1mi73" in {m["project_id"] for m in servers[profile]}, "Packet Fixer fora do servidor"
            assert "lfHFW1mp" not in {m["project_id"] for m in servers[profile]}, "JourneyMap é só do cliente"
            assert not any(n.startswith(("kubejs/client_scripts/", "schematics/")) for n in server.namelist())
            for config in ("config/modernfix-mixins.properties", "config/everycomp-client.toml",
                           "config/fancymenu/options.txt", "config/jei/client/default/jei-client.ini",
                           "options.txt", "config/sodium-options.json"):
                assert "overrides/" + config in client.namelist() and config not in server.namelist()
            options = dict(line.split(":", 1) for line in client.read("overrides/options.txt").decode().splitlines())
            assert (options["renderDistance"], options["simulationDistance"], options["maxFps"]) == ("6", "5", "60")
            sodium = json.loads(client.read("overrides/config/sodium-options.json"))
            assert sodium["performance"]["chunk_builder_threads"] == 2
            dh = "overrides/config/DistantHorizons.toml"
            assert (dh in client.namelist()) == (profile == "visual")
            assert "config/DistantHorizons.toml" not in server.namelist()
            if profile == "visual":
                cfg = tomllib.loads(client.read(dh).decode())
                assert cfg["common"]["worldGenerator"]["generatorPlan"] == "DISABLED"
                assert cfg["common"]["multiThreading"]["numberOfThreads"] == 2
                graphics = cfg["client"]["advanced"]["graphics"]
                assert graphics["quality"]["lodChunkRenderDistanceRadius"] == 64
                assert graphics["quality"]["maxHorizontalResolution"] == "TWO_BLOCKS"
                assert graphics["enableSsao"] is graphics["enableAntiAliasing"] is False
                assert graphics["genericRendering"]["enableGenericRendering"] is False
                assert b"enableShaders=false" in client.read("overrides/config/iris.properties")
            for side, bundle, prefix in (("server", server, ""), ("client", client, "overrides/")):
                for source, rel in pack.overrides(profile, side):
                    assert bundle.read(prefix + rel.as_posix()) == source.read_bytes()
                assert b"varInt21=4" in bundle.read(prefix + "config/packetfixer.properties").splitlines()
                assert (prefix + "config/ssrd-common.toml" in bundle.namelist()) == (profile != "fallback")
                cfg = tomllib.loads(bundle.read(prefix + "config/everycomp-hazardous.toml").decode())
                assert {"another_furniture", "chipped", "handcrafted", "rechiseled"} <= set(cfg["module"]["blacklist"])
                creative = tomllib.loads(bundle.read(prefix + "config/everycomp-common.toml").decode())["general"]
                assert creative["creative_tab"] is creative["tab_item_search"] is creative["no_mod_creative_tab"] is True
                assert json.loads(bundle.read(prefix + "kubejs/config/web_server.json"))["enabled"] is False
                orb = json.loads(bundle.read(prefix + "kubejs/data/cataclysm_spellbooks/irons_spellbooks/"
                                                    "upgrade_orb_type/technomancy_power.json"))
                assert orb == {
                    "amount": 0.05, "attribute": "cataclysm_spellbooks:technomancy_spell_power",
                    "containerItem": {"count": 1, "id": "cataclysm_spellbooks:technomancy_upgrade_orb"},
                    "operation": "add_multiplied_base",
                }
            props = dict(line.split("=", 1) for line in server.read("server.properties").decode().splitlines())
            assert props["online-mode"] == props["white-list"] == props["enforce-whitelist"] == "true"
            assert props["server-ip"] == "127.0.0.1" and props["pvp"] == "false"
    assert servers["core"] == servers["visual"]
    assert servers["fallback"] == [m for m in servers["core"] if m["project_id"] != pack.SSRD]


def check_cosmonautics_profile():
    lock = pack.load_lock()
    main_projects = {mod["project_id"] for mod in lock["mods"]}
    profile = pack.EXPERIMENTAL_PROFILE
    selected = pack.select_profile(lock, profile)
    pack.build(selected, profile)
    checksum = pack.DIST / f"SHA256-{profile}.txt"
    first = checksum.read_bytes()
    pack.build(selected, profile)
    assert first == checksum.read_bytes(), "Build experimental não determinístico"
    base = pack.DIST / f"project-ascension-{selected['version']}"
    chapter = "config/ftbquests/quests/chapters/laboratorio_orbital.snbt"
    with ZipFile(str(base) + ".mrpack") as client, ZipFile(str(base) + "-server.zip") as server:
        index = json.loads(client.read("modrinth.index.json"))
        assert {"micg1iTH", "1837667", "hS575ieU"} <= main_projects
        assert len(index["files"]) == len(pack.EXPERIMENTAL_MODS) + 1
        assert any("cosmonautics-" in mod["path"] for mod in index["files"])
        assert not any("adastra" in mod["path"] for mod in index["files"])
        assert "overrides/" + chapter in client.namelist() and chapter in server.namelist()
        assert not any("atlas_expedicoes.snbt" in path or "kubejs/" in path for path in server.namelist())
        assert b"level-name=cosmonautics-lab" in server.read("server.properties")
        assert client.testzip() is None and server.testzip() is None


def check_backup():
    with TemporaryDirectory() as folder:
        base = Path(folder).resolve()
        source, restored, archive = base / "source", base / "copy", base / "test.zip"
        (source / "world/sublevels").mkdir(parents=True)
        (source / "world/level.dat").write_bytes(b"level")
        (source / "server.properties").write_text("level-name=world\n")
        backup.save(source, archive)
        backup.restore(restored, archive)
        assert (restored / "world/sublevels").is_dir()
        assert (restored / "world/level.dat").read_bytes() == b"level"
        assert not (restored / "world/session.lock").exists()
        for operation, target in ((backup.save, source), (backup.restore, restored)):
            try:
                operation(target, archive)
            except FileExistsError:
                continue
            raise AssertionError("Destino existente reutilizado")


if __name__ == "__main__":
    check_profiles()
    check_cosmonautics_profile()
    check_backup()
    print("OK: perfis principais e laboratório reproduzíveis, separação cliente/servidor e backup")
