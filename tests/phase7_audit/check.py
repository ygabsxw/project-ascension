"""Check the isolated server dump after /reload and /ascension_endgame."""
import json
from pathlib import Path
import re
import sys

pack = Path(__file__).resolve().parents[2] / "pack"
spec = json.loads((pack / "progression/eras.json").read_text())
dump = json.loads(Path(sys.argv[1]).read_text())
registry = set(dump["ids"])
assert dump["emc"] == spec["emc_values"], "Unexpected live EMC mapping"
required = set(spec["emc_exclusions"])
for era in spec["eras"]:
    required.update(era["gated_items"])
assert required <= registry, sorted(required - registry)

js = (pack / "kubejs/server_scripts/01_ascension_progression.js").read_text()
expected = set(re.findall(r'\.id\("(ascension:[^"]+)"\)', js))
expected.add("ascension:orbital_fusion")
recipes = dump["recipes"]
assert set(recipes) == expected, expected.symmetric_difference(recipes)
for name, result in recipes.items():
    assert not result["incomplete"] and result["count"] > 0, (name, result)
    assert result["item"] in registry and result["item"] != "minecraft:air", name
    assert "error" not in result, (name, result)

for name, (item, count) in {
    "cosmic_matrix_antimatter": ("ascension:cosmic_matrix", 1),
    "cosmic_matrix_oritech": ("ascension:cosmic_matrix", 1),
    "ascension_core_chaotic": ("ascension:ascension_core", 1),
    "ascension_core_infinity": ("ascension:ascension_core", 1),
    "industrial_infinity_catalyst": ("avaritia:infinity_catalyst", 2),
    "infinity_batch": ("avaritia:infinity_ingot", 8),
}.items():
    result = recipes["ascension:" + name]
    assert result["matches"] and result["assembled"] == count and result["item"] == item, result
assert recipes["ascension:infinity_batch"]["returned"] == "ascension:ascension_core"
assert recipes["ascension:orbital_fusion"]["item"] == "draconicevolution:awakened_core"
assert recipes["ascension:orbital_fusion"]["count"] == 2
print(f"OK: {len(registry)} items, {len(dump['emc'])} positive EMC, {len(recipes)} recipes, 6 grids")
