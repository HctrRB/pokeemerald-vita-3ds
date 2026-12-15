#!/usr/bin/env python3
"""Unit tests for the deterministic wiki Pokédex & Hoenn area generator."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tools.wiki.generate_wiki_data import WikiGeneratorError, generate_data, main

REPO_ROOT = Path(__file__).resolve().parents[2]


class GenerateWikiDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = generate_data(REPO_ROOT, source_tag="v0.7")
        cls.pokedex = cls.result["pokedex"]
        cls.hoenn = cls.result["hoenn"]
        cls.by_id = {s["id"]: s for s in cls.pokedex["species"]}
        cls.by_slug = {a["slug"]: a for a in cls.hoenn["areas"]}

    def test_deterministic_serialization(self) -> None:
        second = generate_data(REPO_ROOT, source_tag="v0.7")
        first_pk = json.dumps(self.pokedex, ensure_ascii=False, separators=(",", ":"))
        second_pk = json.dumps(second["pokedex"], ensure_ascii=False, separators=(",", ":"))
        first_hn = json.dumps(self.hoenn, ensure_ascii=False, separators=(",", ":"))
        second_hn = json.dumps(second["hoenn"], ensure_ascii=False, separators=(",", ":"))
        self.assertEqual(first_pk, second_pk)
        self.assertEqual(first_hn, second_hn)

    def test_national_and_hoenn_dex_counts_and_ids(self) -> None:
        species = self.pokedex["species"]
        self.assertEqual(len(species), 386)
        self.assertEqual([s["id"] for s in species], list(range(1, 387)))
        self.assertEqual(len({s["slug"] for s in species}), 386)

        self.assertIsNone(self.by_id[1]["hoennId"])
        self.assertEqual(self.by_id[252]["hoennId"], 1)
        self.assertEqual(self.by_id[358]["hoennId"], 151)
        self.assertEqual(self.by_id[385]["hoennId"], 201)
        self.assertEqual(self.by_id[386]["hoennId"], 202)

    def test_jirachi_and_deoxys_entries(self) -> None:
        jirachi = self.by_id[385]
        self.assertEqual(jirachi["types"], ["steel", "psychic"])
        self.assertEqual(jirachi["abilities"], ["serene-grace"])
        self.assertEqual(jirachi["stats"]["bst"], 600)
        self.assertEqual(jirachi["wild"], [])
        self.assertEqual(jirachi["events"], ["jirachi"])
        self.assertEqual(jirachi["eventPartners"], ["celebi", "deoxys"])

        deoxys = self.by_id[386]
        self.assertEqual(deoxys["types"], ["psychic"])
        self.assertEqual(deoxys["abilities"], ["pressure"])
        self.assertEqual(deoxys["stats"]["atk"], 150)
        self.assertEqual(deoxys["wild"], [])
        self.assertEqual(deoxys["events"], ["deoxys"])

    def test_alternate_and_vita_evolutions_preserved(self) -> None:
        eevee_targets = {e["target"]: e for e in self.by_id[133]["evolutionsTo"]}
        self.assertEqual(set(eevee_targets), {134, 135, 136, 196, 197})
        self.assertEqual(eevee_targets[196]["method"], "friendship_day")
        self.assertEqual(eevee_targets[196]["hours"], "12:00–23:59")
        self.assertEqual(eevee_targets[197]["method"], "friendship_night")
        self.assertEqual(eevee_targets[197]["hours"], "00:00–11:59")
        self.assertEqual(self.by_id[196]["evolutionsFrom"][0]["source"], 133)

        wurmple_methods = {e["method"] for e in self.by_id[265]["evolutionsTo"]}
        self.assertEqual(wurmple_methods, {"level_silcoon", "level_cascoon"})

        nincada_methods = {e["method"] for e in self.by_id[290]["evolutionsTo"]}
        self.assertEqual(nincada_methods, {"level_ninjask", "level_shedinja"})

        tyrogue_targets = {e["target"] for e in self.by_id[236]["evolutionsTo"]}
        self.assertEqual(tyrogue_targets, {106, 107, 237})

        kadabra_evo = self.by_id[64]["evolutionsTo"][0]
        self.assertEqual(kadabra_evo["method"], "trade")
        self.assertEqual(kadabra_evo["vitaLevel"], 40)

        clamperl_evos = {e["target"]: e for e in self.by_id[366]["evolutionsTo"]}
        self.assertEqual(clamperl_evos[367]["item"], "deep-sea-tooth")
        self.assertEqual(clamperl_evos[368]["item"], "deep-sea-scale")
        self.assertEqual(clamperl_evos[367]["vitaLevel"], 40)

        feebas_evo = self.by_id[349]["evolutionsTo"][0]
        self.assertEqual(feebas_evo["method"], "beauty")
        self.assertEqual(feebas_evo["param"], 170)

    def test_timed_encounters_and_untouched_methods(self) -> None:
        ledyba_r101 = [w for w in self.by_id[165]["wild"] if w["area"] == "route101"][0]
        self.assertTrue(ledyba_r101["timedModified"])
        self.assertEqual(list(ledyba_r101["phases"].keys()), ["morning"])
        self.assertEqual(ledyba_r101["phases"]["morning"]["rate"], 20)

        zangoose_r114 = [w for w in self.by_id[335]["wild"] if w["area"] == "route114"][0]
        self.assertEqual(zangoose_r114["phases"]["morning"]["rate"], 4)
        self.assertEqual(zangoose_r114["phases"]["day"]["rate"], 9)
        self.assertNotIn("night", zangoose_r114["phases"])

        seviper_r114 = [w for w in self.by_id[336]["wild"] if w["area"] == "route114"][0]
        self.assertEqual(seviper_r114["phases"]["base"]["rate"], 9)
        self.assertEqual(seviper_r114["phases"]["morning"]["rate"], 5)
        self.assertEqual(seviper_r114["phases"]["night"]["rate"], 9)

        # Runtime expectedSpecies mismatch slots stay untouched (Route 116 slot 1 = Whismur, Route 117 slot 1 = Oddish).
        whismur_r116 = [w for w in self.by_id[293]["wild"] if w["area"] == "route116"][0]
        self.assertEqual(whismur_r116["phases"]["all"]["rate"], 20)
        zubat_r116 = [w for w in self.by_id[41]["wild"] if w["area"] == "route116"][0]
        self.assertNotIn("morning", zubat_r116["phases"])
        self.assertEqual(zubat_r116["phases"]["night"]["rate"], 5)

        oddish_r117 = [w for w in self.by_id[43]["wild"] if w["area"] == "route117"][0]
        self.assertEqual(oddish_r117["phases"]["morning"]["rate"], 30)
        self.assertEqual(oddish_r117["phases"]["day"]["rate"], 40)
        self.assertEqual(oddish_r117["phases"]["night"]["rate"], 40)

        # Fishing / Water remain identical across phases and use exact rod groups.
        r114_sub = self.by_slug["route114"]["submaps"][0]["encounters"]
        self.assertIn("water", r114_sub)
        self.assertEqual(sum(e["rate"] for e in r114_sub["water"]["entries"]), 100)
        for rod in ("old_rod", "good_rod", "super_rod"):
            self.assertEqual(sum(e["rate"] for e in r114_sub["fishing"][rod]), 100)

    def test_hoenn_joins_aliases_and_special_encounters(self) -> None:
        self.assertIn("desert-underpass", self.by_slug["route114"]["linkedSpecialAreas"])
        self.assertEqual(self.by_slug["desert-underpass"]["dexnavGroup"]["slug"], "route114")
        self.assertIn("petalburg-woods", self.by_slug["route104"]["linkedSpecialAreas"])
        self.assertIn("underwater-route124", self.by_slug["route124"]["linkedSpecialAreas"])
        self.assertIn("underwater-route126", self.by_slug["route126"]["linkedSpecialAreas"])

        # Meteor Falls submaps sorted naturally (1F before B1F before Steven's Cave) and linked to Jirachi.
        mf = self.by_slug["meteor-falls"]
        self.assertIn("jirachi", mf["relatedEvents"])
        self.assertEqual(mf["submaps"][0]["id"], "gMeteorFalls_1F_1R")
        self.assertEqual(mf["submaps"][-1]["id"], "gMeteorFalls_StevensCave")

        # Cave of Origin excludes unreachable RS leftover rooms.
        coo_ids = [s["id"] for s in self.by_slug["cave-of-origin"]["submaps"]]
        self.assertEqual(coo_ids, ["gCaveOfOrigin_Entrance", "gCaveOfOrigin_1F"])

        # Special Route 119 Feebas tiles and Route 130 Mirage Island preserved accurately.
        r119 = self.by_slug["route119"]["submaps"][0]["encounters"]
        self.assertEqual(r119["specialFishing"][0]["species"], 349)
        self.assertEqual(self.by_slug["route130"]["submaps"][0]["special"], "mirage_island")

    def test_check_cli_matches_committed_files(self) -> None:
        rc = main(["--check", "--root", str(REPO_ROOT), "--source-tag", "v0.7"])
        self.assertEqual(rc, 0)

    def test_fails_loudly_on_unsupported_c_expression(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            rel_files = [
                "include/constants/species.h",
                "include/constants/pokedex.h",
                "include/constants/abilities.h",
                "src/pokemon.c",
                "src/data/text/abilities.h",
                "src/data/items.h",
                "src/data/text/species_names.h",
                "src/data/pokemon/species_info.h",
                "src/data/pokemon/evolution.h",
                "src/platform/vita/vita_extras.c",
            ]
            for rf in rel_files:
                dst = tmp_root / rf
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPO_ROOT / rf, dst)

            si_path = tmp_root / "src/data/pokemon/species_info.h"
            text = si_path.read_text(encoding="utf-8")
            broken = text.replace(".baseHP        = 45,", ".baseHP        = SOME_WEIRD_MACRO(45),", 1)
            si_path.write_text(broken, encoding="utf-8")

            with self.assertRaises(WikiGeneratorError) as ctx:
                generate_data(tmp_root, source_tag="v0.7", source_commit_override="deadbeef")
            self.assertIn("species_info.h", str(ctx.exception))
            self.assertIn("SPECIES_BULBASAUR", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
