"""Regressões dos presets gráficos. Execute com python3 tests/desempenho/test_perfis.py."""
import contextlib
from io import StringIO
import json
from pathlib import Path
import runpy
import shutil
from tempfile import TemporaryDirectory
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "pack/client-overrides"
SCRIPT = runpy.run_path(str(CLIENT / "common/ajustes/aplicar_perfil.py"))


class VideoProfilesTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.instance = Path(temporary.name).resolve()
        for folder in ("config", "mods", "saves", "shaderpacks"):
            (self.instance / folder).mkdir()
        self.source_options = (
            b"version:3955\r\nlang:pt_br\r\nrenderDistance:6\r\n"
            b"soundCategory_master:0.3\r\nkey_key.forward:key.keyboard.z\r\n"
            b"simulationDistance:9\r\nenableVsync:false\r\n"
        )
        (self.instance / "options.txt").write_bytes(self.source_options)
        (self.instance / "saves/world-marker").write_bytes(b"mundo")
        (self.instance / SCRIPT["SODIUM"]).write_text(
            '{"performance":{"chunk_builder_threads":10,"animate_only_visible_textures":true},'
            '"quality":{"leaves_quality":"FAST"}}', encoding="utf-8"
        )
        for name in ("fallingleaves-1.21.1-2.6.0.jar", "particular-1.21.1-NeoForge-1.6.3.jar"):
            (self.instance / "mods" / name).touch()
        (self.instance / SCRIPT["PARTICULAR"]).write_text(
            "[general.enabledEffects]\n\tfallingLeaves = true # testar\n\tsableSplashes = true\n",
            encoding="utf-8",
        )

    def plan(self, machine="mac-apple-silicon", level="performance", shader=False):
        return SCRIPT["build_plan"](self.instance, machine, level, shader)

    def apply(self, plan):
        with contextlib.redirect_stdout(StringIO()):
            SCRIPT["apply_plan"](self.instance, plan)

    def add_visual(self):
        dh = SCRIPT["DH"]
        shutil.copyfile(CLIENT / "visual" / dh, self.instance / dh)
        (self.instance / "mods/DistantHorizons-3.5.0-1.21.1-fabric-neoforge.jar").touch()

    def test_preview_and_apply_preserve_preferences(self):
        plan = self.plan()
        self.assertEqual((self.instance / "options.txt").read_bytes(), self.source_options)
        self.assertFalse(list(self.instance.glob("backup-ajustes-*")))
        self.apply(plan)
        after = (self.instance / "options.txt").read_bytes()
        for line in self.source_options.splitlines(keepends=True):
            self.assertIn(line, after)
        sodium = json.loads((self.instance / SCRIPT["SODIUM"]).read_bytes())
        self.assertTrue(sodium["performance"]["animate_only_visible_textures"])
        self.assertEqual(sodium["quality"]["leaves_quality"], "FAST")
        particular = (self.instance / SCRIPT["PARTICULAR"]).read_text(encoding="utf-8")
        self.assertIn("fallingLeaves = false # testar", particular)
        self.assertIn("sableSplashes = true", particular)
        self.assertEqual((self.instance / "saves/world-marker").read_bytes(), b"mundo")
        self.assertFalse((self.instance / SCRIPT["IRIS"]).exists())
        self.assertFalse((self.instance / SCRIPT["DH"]).exists())
        backup, = self.instance.glob("backup-ajustes-*")
        self.assertEqual((backup / "options.txt").read_bytes(), self.source_options)
        self.assertEqual(self.plan(), {})

    def test_optional_dh_is_bounded_for_all_profiles(self):
        self.add_visual()
        dh = SCRIPT["DH"]
        root = self.instance / dh
        root.write_text(root.read_text(encoding="utf-8").replace(
            'generatorPlan = "DISABLED"', 'generatorPlan = "FULL"'
        ), encoding="utf-8")
        for machine, levels in SCRIPT["PROFILES"].items():
            for level, values in levels.items():
                with self.subTest(machine=machine, level=level):
                    plan = self.plan(machine, level)
                    parsed = tomllib.loads(plan[dh][1])
                    self.assertEqual(parsed["common"]["worldGenerator"]["generatorPlan"], "DISABLED")
                    graphics = parsed["client"]["advanced"]["graphics"]
                    self.assertEqual(graphics["quality"]["lodChunkRenderDistanceRadius"], values.dh_radius)
                    self.assertFalse(graphics["genericRendering"]["enableGenericRendering"])

    def test_fallback_rejects_shader_and_opt_in_stages_without_enabling(self):
        with self.assertRaisesRegex(ValueError, "exige o Iris"):
            self.plan(shader=True)
        selected = SCRIPT["MAKEUP"]
        (self.instance / "mods/iris-neoforge-1.8.14-beta.1+mc1.21.1.jar").touch()
        (self.instance / f"shaderpacks/{selected}").touch()
        shader_settings = self.instance / f"shaderpacks/{selected}.txt"
        shader_settings.write_text("WAVING=0\n", encoding="utf-8")
        path = self.instance / SCRIPT["IRIS"]
        config = "enableShaders=true\nshaderPack=Personal.zip\ncolorSpace=SRGB\n"
        path.write_text(config, encoding="utf-8")
        self.assertNotIn(SCRIPT["IRIS"], self.plan())
        self.apply(self.plan(shader=True))
        self.assertEqual(path.read_text(encoding="utf-8"),
                         f"enableShaders=false\nshaderPack={selected}\ncolorSpace=SRGB\n")
        self.assertEqual(shader_settings.read_text(encoding="utf-8"), "WAVING=0\n")

    def test_invalid_optional_config_blocks_plan(self):
        self.add_visual()
        dh = self.instance / SCRIPT["DH"]
        dh.write_text("# Configuração incompleta\n_version = 6\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Configuração incompatível"):
            self.plan()
        self.assertEqual((self.instance / "options.txt").read_bytes(), self.source_options)


if __name__ == "__main__":
    unittest.main()
