#!/usr/bin/env python3
"""Generate deterministic Pokédex and Hoenn area JSON data from repo sources."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.wiki.locale_data import (
    ABILITIES_I18N,
    EVO_ITEMS,
    MAPSEC_META,
    SUBMAP_LABELS,
    TYPES,
    build_species_aliases,
    format_species_name,
    make_slug,
)

EXCLUDED_UNUSED_MAPS = frozenset(
    {
        "MAP_CAVE_OF_ORIGIN_UNUSED_RUBY_SAPPHIRE_MAP1",
        "MAP_CAVE_OF_ORIGIN_UNUSED_RUBY_SAPPHIRE_MAP2",
        "MAP_CAVE_OF_ORIGIN_UNUSED_RUBY_SAPPHIRE_MAP3",
    }
)

SCHEMA_VERSION = 1


class WikiGeneratorError(RuntimeError):
    """Raised loudly when a C/JSON source construct cannot be parsed safely."""

    def __init__(self, file_path: Path, message: str) -> None:
        super().__init__(f"{file_path}: {message}")
        self.file_path = file_path


def _strip_c_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    return text


def _read_text(path: Path) -> str:
    if not path.is_file():
        raise WikiGeneratorError(path, "required source file is missing")
    return path.read_text(encoding="utf-8")


def parse_species_constants(path: Path) -> tuple[dict[str, int], int]:
    """Parse SPECIES_* constants and NUM_SPECIES from include/constants/species.h."""
    cleaned = _strip_c_comments(_read_text(path))
    consts: dict[str, int] = {}
    in_unown_block = False
    for line_no, raw_line in enumerate(cleaned.splitlines(), 1):
        line = raw_line.strip()
        if not line.startswith("#define"):
            continue
        m = re.match(r"^#define\s+([A-Z0-9_]+)\s+(.+)$", line)
        if not m:
            continue
        name, expr = m.group(1), m.group(2).strip()
        if name == "GUARD_CONSTANTS_SPECIES_H":
            continue
        if name.startswith("SPECIES_UNOWN_"):
            in_unown_block = True
            continue
        if name == "NUM_SPECIES":
            if expr not in consts:
                raise WikiGeneratorError(path, f"line {line_no}: unresolved NUM_SPECIES={expr!r}")
            consts[name] = consts[expr]
            continue
        if not name.startswith("SPECIES_"):
            continue
        if expr.isdigit():
            consts[name] = int(expr)
        elif expr.startswith("SPECIES_") and "+" in expr:
            # Handle sequential macros if introduced later (e.g., SPECIES_FOO + 1).
            parts = [p.strip() for p in expr.split("+")]
            if len(parts) == 2 and parts[0] in consts and parts[1].isdigit():
                consts[name] = consts[parts[0]] + int(parts[1])
            else:
                raise WikiGeneratorError(path, f"line {line_no}: unsupported species expression {name}={expr!r}")
        elif expr in consts:
            consts[name] = consts[expr]
        else:
            if not in_unown_block or name == "SPECIES_EGG":
                raise WikiGeneratorError(path, f"line {line_no}: unsupported species expression {name}={expr!r}")
    if "NUM_SPECIES" not in consts:
        raise WikiGeneratorError(path, "NUM_SPECIES definition not found")
    return consts, consts["NUM_SPECIES"]


def parse_pokedex_constants(path: Path) -> tuple[dict[str, int], dict[str, int], int, int]:
    """Parse National and Hoenn Pokédex enums and counts from include/constants/pokedex.h."""
    cleaned = _strip_c_comments(_read_text(path))
    m_nat = re.search(r"enum\s*\{\s*(NATIONAL_DEX_NONE.*?)^\};", cleaned, re.S | re.M)
    if not m_nat:
        raise WikiGeneratorError(path, "could not locate National Pokédex enum")
    nat_names = re.findall(r"\b(NATIONAL_DEX_[A-Z0-9_]+)\b", m_nat.group(1))
    nat_map = {name: idx for idx, name in enumerate(nat_names)}

    m_hoenn = re.search(r"enum\s*\{\s*(HOENN_DEX_NONE.*?)^\};", cleaned, re.S | re.M)
    if not m_hoenn:
        raise WikiGeneratorError(path, "could not locate Hoenn Pokédex enum")
    hoenn_names = re.findall(r"\b(HOENN_DEX_[A-Z0-9_]+)\b", m_hoenn.group(1))
    hoenn_map = {name: idx for idx, name in enumerate(hoenn_names)}

    m_nat_cnt = re.search(r"^#define\s+NATIONAL_DEX_COUNT\s+(NATIONAL_DEX_[A-Z0-9_]+)\s*$", cleaned, re.M)
    m_hoenn_cnt = re.search(r"^#define\s+HOENN_DEX_COUNT\s+(HOENN_DEX_[A-Z0-9_]+)\s*$", cleaned, re.M)
    if not m_nat_cnt or m_nat_cnt.group(1) not in nat_map:
        raise WikiGeneratorError(path, "could not resolve NATIONAL_DEX_COUNT")
    if not m_hoenn_cnt or m_hoenn_cnt.group(1) not in hoenn_map:
        raise WikiGeneratorError(path, "could not resolve HOENN_DEX_COUNT")
    return nat_map, hoenn_map, nat_map[m_nat_cnt.group(1)], hoenn_map[m_hoenn_cnt.group(1)]


def parse_species_to_national(
    path: Path, species_consts: dict[str, int], nat_map: dict[str, int], num_species: int
) -> dict[str, int]:
    """Parse sSpeciesToNationalPokedexNum from src/pokemon.c without assuming 1:1 ordering."""
    cleaned = _strip_c_comments(_read_text(path))
    m = re.search(r"sSpeciesToNationalPokedexNum\[NUM_SPECIES\s*-\s*1\]\s*=\s*\{(.*?)\};", cleaned, re.S)
    if not m:
        raise WikiGeneratorError(path, "sSpeciesToNationalPokedexNum table not found")

    body = m.group(1)
    result: dict[str, int] = {}
    for entry_no, raw_line in enumerate(body.splitlines(), 1):
        line = raw_line.strip().rstrip(",")
        if not line:
            continue
        m_macro = re.fullmatch(r"SPECIES_TO_NATIONAL\(([A-Z0-9_]+)\)", line)
        if m_macro:
            token = m_macro.group(1)
            sp_const = f"SPECIES_{token}"
            nat_const = f"NATIONAL_DEX_{token}"
            if sp_const not in species_consts:
                raise WikiGeneratorError(path, f"unknown species symbol {sp_const!r}")
            if nat_const not in nat_map:
                raise WikiGeneratorError(path, f"unknown national dex symbol {nat_const!r}")
            result[sp_const] = nat_map[nat_const]
            continue
        m_explicit = re.fullmatch(r"\[(SPECIES_[A-Z0-9_]+)\s*-\s*1\]\s*=\s*(NATIONAL_DEX_[A-Z0-9_]+)", line)
        if m_explicit:
            sp_const, nat_const = m_explicit.group(1), m_explicit.group(2)
            if sp_const not in species_consts or nat_const not in nat_map:
                raise WikiGeneratorError(path, f"unknown explicit mapping {line!r}")
            result[sp_const] = nat_map[nat_const]
            continue
        raise WikiGeneratorError(path, f"unsupported sSpeciesToNationalPokedexNum expression row {entry_no}: {line!r}")

    if len(result) != num_species - 1:
        raise WikiGeneratorError(path, f"expected {num_species - 1} species mappings, found {len(result)}")
    return result


def parse_abilities(const_path: Path, text_path: Path) -> dict[str, dict[str, str]]:
    """Parse ABILITY_* constants and verify EN/ES coverage."""
    consts_cleaned = _strip_c_comments(_read_text(const_path))
    ability_consts = {
        m.group(1): int(m.group(2))
        for m in re.finditer(r"^#define\s+(ABILITY_[A-Z0-9_]+)\s+(\d+)\s*$", consts_cleaned, re.M)
    }
    text_cleaned = _strip_c_comments(_read_text(text_path))
    raw_names = dict(re.findall(r"\[(ABILITY_[A-Z0-9_]+)\]\s*=\s*_\(\"([^\"]+)\"\)", text_cleaned))
    if not raw_names:
        raise WikiGeneratorError(text_path, "failed to parse gAbilityNames")

    out: dict[str, dict[str, str]] = {}
    for ab_const in ability_consts:
        if ab_const == "ABILITY_NONE":
            continue
        if ab_const not in raw_names:
            raise WikiGeneratorError(text_path, f"missing English name for {ab_const}")
        if ab_const not in ABILITIES_I18N:
            raise WikiGeneratorError(text_path, f"missing ES localization mapping in tools/wiki/locale_data.py for {ab_const}")
        out[ab_const] = {
            "id": make_slug(ab_const.removeprefix("ABILITY_")),
            "en": ABILITIES_I18N[ab_const]["en"],
            "es": ABILITIES_I18N[ab_const]["es"],
        }
    return out


def parse_evo_items(items_path: Path) -> dict[str, dict[str, str]]:
    """Verify every item defined in EVO_ITEMS exists in src/data/items.h."""
    cleaned = _strip_c_comments(_read_text(items_path))
    found = set(re.findall(r"\[(ITEM_[A-Z0-9_]+)\]\s*=", cleaned))
    for item_const in EVO_ITEMS:
        if item_const not in found:
            raise WikiGeneratorError(items_path, f"evolution item {item_const} not found in gItems_ROM")
    return EVO_ITEMS


def parse_species_names(path: Path) -> dict[str, str]:
    """Parse gSpeciesNames_ROM indexed by SPECIES_* constants."""
    cleaned = _strip_c_comments(_read_text(path))
    entries = dict(re.findall(r"\[(SPECIES_[A-Z0-9_]+)\]\s*=\s*_\(\"([^\"]+)\"\)", cleaned))
    if not entries:
        raise WikiGeneratorError(path, "no entries found in gSpeciesNames_ROM")
    return entries


def _split_top_level_blocks(array_body: str, path: Path) -> list[tuple[str, str]]:
    """Extract `[KEY] = { ... }` blocks from C designated initializers, failing on trailing garbage."""
    blocks: list[tuple[str, str]] = []
    idx = 0
    n = len(array_body)
    key_re = re.compile(r"\[([A-Z0-9_]+)\]\s*=")
    while idx < n:
        while idx < n and array_body[idx] in " \t\r\n,":
            idx += 1
        if idx >= n:
            break
        m = key_re.match(array_body, idx)
        if not m:
            snippet = array_body[idx : idx + 60].strip()
            raise WikiGeneratorError(path, f"unexpected initializer syntax near {snippet!r}")
        key = m.group(1)
        pos = m.end()
        while pos < n and array_body[pos] in " \t\r\n":
            pos += 1
        if pos >= n:
            raise WikiGeneratorError(path, f"unterminated initializer for {key}")
        if array_body[pos] != "{":
            end_comma = array_body.find(",", pos)
            if end_comma == -1:
                end_comma = n
            val = array_body[pos:end_comma].strip()
            blocks.append((key, val))
            idx = end_comma + 1
            continue
        depth = 0
        start = pos
        while pos < n:
            ch = array_body[pos]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    blocks.append((key, array_body[start + 1 : pos]))
                    pos += 1
                    break
            pos += 1
        else:
            raise WikiGeneratorError(path, f"unbalanced braces inside initializer for {key}")
        idx = pos
    return blocks


def _eval_gender_ratio(expr: str, path: Path, species_const: str) -> dict[str, Any]:
    expr = expr.strip()
    if expr == "MON_GENDERLESS":
        return {"kind": "genderless"}
    if expr == "MON_MALE":
        return {"kind": "male_only"}
    if expr == "MON_FEMALE":
        return {"kind": "female_only"}
    m = re.fullmatch(r"PERCENT_FEMALE\(\s*([0-9]+(?:\.[0-9]+)?)\s*\)", expr)
    if m:
        pct = float(m.group(1))
        return {"kind": "ratio", "femalePct": int(pct) if pct.is_integer() else pct}
    raise WikiGeneratorError(path, f"{species_const}: unsupported genderRatio expression {expr!r}")


def _extract_designated_fields(body: str, path: Path, species_const: str) -> dict[str, str]:
    """Parse `.field = value` pairs inside a species_info brace body."""
    fields: dict[str, str] = {}
    idx = 0
    n = len(body)
    field_re = re.compile(r"\.([a-zA-Z0-9_]+)\s*=")
    while idx < n:
        while idx < n and body[idx] in " \t\r\n,":
            idx += 1
        if idx >= n:
            break
        m = field_re.match(body, idx)
        if not m:
            snippet = body[idx : idx + 60].strip()
            raise WikiGeneratorError(path, f"{species_const}: unsupported expression {snippet!r}")
        name = m.group(1)
        pos = m.end()
        while pos < n and body[pos] in " \t\r\n":
            pos += 1
        depth_brace = 0
        depth_paren = 0
        start = pos
        while pos < n:
            ch = body[pos]
            if ch == "{":
                depth_brace += 1
            elif ch == "}":
                depth_brace -= 1
            elif ch == "(":
                depth_paren += 1
            elif ch == ")":
                depth_paren -= 1
            elif ch == "," and depth_brace == 0 and depth_paren == 0:
                break
            pos += 1
        fields[name] = body[start:pos].strip()
        idx = pos + 1
    return fields


def parse_species_info(
    path: Path,
    species_to_national: dict[str, int],
    abilities_meta: dict[str, dict[str, str]],
) -> dict[str, dict[str, Any]]:
    """Parse gSpeciesInfo_ROM strictly for all non-Old-Unown entries."""
    cleaned = _strip_c_comments(_read_text(path))
    m_arr = re.search(r"gSpeciesInfo_ROM\[\]\s*=\s*\{(.*)\};\s*$", cleaned, re.S)
    if not m_arr:
        raise WikiGeneratorError(path, "gSpeciesInfo_ROM initializer not found")

    blocks = _split_top_level_blocks(m_arr.group(1), path)
    parsed: dict[str, dict[str, Any]] = {}
    stat_fields = ("baseHP", "baseAttack", "baseDefense", "baseSpAttack", "baseSpDefense", "baseSpeed")

    for sp_const, body in blocks:
        if sp_const == "SPECIES_NONE":
            continue
        nat_id = species_to_national.get(sp_const)
        if nat_id is None:
            raise WikiGeneratorError(path, f"species {sp_const} missing from sSpeciesToNationalPokedexNum")
        if nat_id > 386:
            # Old Unown slots (> 386) stay out of the 386 National Pokédex dataset.
            continue
        fields = _extract_designated_fields(body, path, sp_const)
        for req in (*stat_fields, "types", "abilities", "catchRate", "genderRatio"):
            if req not in fields:
                raise WikiGeneratorError(path, f"{sp_const}: missing required field .{req}")

        stats_vals: dict[str, int] = {}
        for sf in stat_fields:
            raw_num = fields[sf]
            if not raw_num.isdigit():
                raise WikiGeneratorError(path, f"{sp_const}: non-integer .{sf}={raw_num!r}")
            stats_vals[sf] = int(raw_num)

        if not fields["catchRate"].isdigit():
            raise WikiGeneratorError(path, f"{sp_const}: non-integer .catchRate={fields['catchRate']!r}")
        catch_rate = int(fields["catchRate"])

        m_types = re.fullmatch(r"\{\s*(TYPE_[A-Z0-9_]+)\s*,\s*(TYPE_[A-Z0-9_]+)\s*\}", fields["types"])
        if not m_types:
            raise WikiGeneratorError(path, f"{sp_const}: unsupported .types={fields['types']!r}")
        raw_types = [m_types.group(1), m_types.group(2)]
        types: list[str] = []
        for t_const in raw_types:
            if t_const not in TYPES:
                raise WikiGeneratorError(path, f"{sp_const}: unknown or invalid type {t_const!r}")
            t_id = TYPES[t_const]["id"]
            if t_id not in types:
                types.append(t_id)

        m_abs = re.fullmatch(r"\{\s*(ABILITY_[A-Z0-9_]+)\s*,\s*(ABILITY_[A-Z0-9_]+)\s*\}", fields["abilities"])
        if not m_abs:
            raise WikiGeneratorError(path, f"{sp_const}: unsupported .abilities={fields['abilities']!r}")
        abilities: list[str] = []
        for a_const in (m_abs.group(1), m_abs.group(2)):
            if a_const == "ABILITY_NONE":
                continue
            if a_const not in abilities_meta:
                raise WikiGeneratorError(path, f"{sp_const}: unknown ability {a_const!r}")
            a_id = abilities_meta[a_const]["id"]
            if a_id not in abilities:
                abilities.append(a_id)
        if not abilities:
            raise WikiGeneratorError(path, f"{sp_const}: species has zero abilities")

        gender = _eval_gender_ratio(fields["genderRatio"], path, sp_const)
        bst = sum(stats_vals.values())
        parsed[sp_const] = {
            "stats": {
                "hp": stats_vals["baseHP"],
                "atk": stats_vals["baseAttack"],
                "def": stats_vals["baseDefense"],
                "spa": stats_vals["baseSpAttack"],
                "spd": stats_vals["baseSpDefense"],
                "spe": stats_vals["baseSpeed"],
                "bst": bst,
            },
            "types": types,
            "abilities": abilities,
            "catchRate": catch_rate,
            "gender": gender,
        }
    return parsed


def parse_evolution_constants(pokemon_c_path: Path, vita_extras_path: Path) -> dict[str, Any]:
    """Read exact level/friendship/day-night evolution thresholds from C sources."""
    pk_cleaned = _strip_c_comments(_read_text(pokemon_c_path))
    ve_cleaned = _strip_c_comments(_read_text(vita_extras_path))

    def _get_int_define(text: str, name: str, path: Path) -> int:
        m = re.search(rf"^#define\s+{name}\s+([A-Z0-9_]+)\s*$", text, re.M)
        if not m:
            raise WikiGeneratorError(path, f"missing #define {name}")
        val = m.group(1)
        if val == "HOURS_PER_DAY":
            return 24
        if not val.isdigit():
            raise WikiGeneratorError(path, f"unsupported expression for {name}: {val!r}")
        return int(val)

    trade_level = _get_int_define(pk_cleaned, "TRADE_EVO_LEVEL", pokemon_c_path)
    friendship_threshold = _get_int_define(pk_cleaned, "FRIENDSHIP_EVO_THRESHOLD", pokemon_c_path)
    day_begin = _get_int_define(pk_cleaned, "DAY_EVO_HOUR_BEGIN", pokemon_c_path)
    day_end = _get_int_define(pk_cleaned, "DAY_EVO_HOUR_END", pokemon_c_path)
    night_begin = _get_int_define(pk_cleaned, "NIGHT_EVO_HOUR_BEGIN", pokemon_c_path)
    night_end = _get_int_define(pk_cleaned, "NIGHT_EVO_HOUR_END", pokemon_c_path)

    m_default = re.search(r'"trade_evo"\s*,\s*\d+\s*,\s*(\d+)\s*,', ve_cleaned)
    if not m_default:
        raise WikiGeneratorError(vita_extras_path, 'missing "trade_evo" entry in gVitaExtras')

    def _fmt_range(start_h: int, end_h: int) -> str:
        end_m_h = (end_h - 1) if end_h > 0 else 23
        return f"{start_h:02d}:00–{end_m_h:02d}:59"

    return {
        "tradeLevel": trade_level,
        "tradeDefaultEnabled": int(m_default.group(1)) != 0,
        "friendshipThreshold": friendship_threshold,
        "dayHours": _fmt_range(day_begin, day_end),
        "nightHours": _fmt_range(night_begin, night_end),
    }


def parse_evolutions(
    path: Path,
    species_to_national: dict[str, int],
    evo_meta: dict[str, Any],
) -> dict[int, list[dict[str, Any]]]:
    """Parse gEvolutionTable strictly with all Gen 3 EVO_* types preserved."""
    cleaned = _strip_c_comments(_read_text(path))
    m_arr = re.search(r"gEvolutionTable\[NUM_SPECIES\]\[EVOS_PER_MON\]\s*=\s*\{(.*)\};\s*$", cleaned, re.S)
    if not m_arr:
        raise WikiGeneratorError(path, "gEvolutionTable not found")

    evo_by_nat: dict[int, list[dict[str, Any]]] = {}
    blocks = _split_top_level_blocks(m_arr.group(1), path)
    method_map = {
        "EVO_LEVEL": "level",
        "EVO_FRIENDSHIP": "friendship",
        "EVO_FRIENDSHIP_DAY": "friendship_day",
        "EVO_FRIENDSHIP_NIGHT": "friendship_night",
        "EVO_ITEM": "item",
        "EVO_TRADE": "trade",
        "EVO_TRADE_ITEM": "trade_item",
        "EVO_LEVEL_ATK_GT_DEF": "level_atk_gt_def",
        "EVO_LEVEL_ATK_EQ_DEF": "level_atk_eq_def",
        "EVO_LEVEL_ATK_LT_DEF": "level_atk_lt_def",
        "EVO_LEVEL_SILCOON": "level_silcoon",
        "EVO_LEVEL_CASCOON": "level_cascoon",
        "EVO_LEVEL_NINJASK": "level_ninjask",
        "EVO_LEVEL_SHEDINJA": "level_shedinja",
        "EVO_BEAUTY": "beauty",
    }

    for sp_const, body in blocks:
        if sp_const not in species_to_national:
            raise WikiGeneratorError(path, f"unknown source species {sp_const!r}")
        src_nat = species_to_national[sp_const]
        if src_nat > 386:
            raise WikiGeneratorError(path, f"unexpected evolution entry on Old Unown {sp_const!r}")

        tuples = re.findall(r"\{([^{}]+)\}", body)
        if not tuples:
            raise WikiGeneratorError(path, f"{sp_const}: empty evolution initializer {body!r}")
        # Confirm nothing exists outside those inner {a, b, c} tuples.
        remainder = re.sub(r"\{[^{}]+\}", "", body).replace(",", "").strip()
        if remainder:
            raise WikiGeneratorError(path, f"{sp_const}: trailing unparsed syntax {remainder!r}")

        parsed_list: list[dict[str, Any]] = []
        for tup in tuples:
            parts = [p.strip() for p in tup.split(",")]
            if len(parts) != 3:
                raise WikiGeneratorError(path, f"{sp_const}: expected 3 fields in {{{tup}}}")
            raw_method, raw_param, raw_target = parts
            if raw_method not in method_map:
                raise WikiGeneratorError(path, f"{sp_const}: unknown evolution method {raw_method!r}")
            if raw_target not in species_to_national:
                raise WikiGeneratorError(path, f"{sp_const}: unknown target species {raw_target!r}")
            target_nat = species_to_national[raw_target]
            edge: dict[str, Any] = {
                "target": target_nat,
                "method": method_map[raw_method],
            }
            if raw_method in ("EVO_ITEM", "EVO_TRADE_ITEM"):
                if raw_param not in EVO_ITEMS:
                    raise WikiGeneratorError(path, f"{sp_const}: unmapped evolution item {raw_param!r}")
                edge["item"] = EVO_ITEMS[raw_param]["id"]
                if raw_method == "EVO_TRADE_ITEM":
                    edge["vitaLevel"] = evo_meta["tradeLevel"]
            elif raw_method == "EVO_TRADE":
                if raw_param != "0":
                    raise WikiGeneratorError(path, f"{sp_const}: unexpected EVO_TRADE param {raw_param!r}")
                edge["vitaLevel"] = evo_meta["tradeLevel"]
            elif raw_method in ("EVO_FRIENDSHIP", "EVO_FRIENDSHIP_DAY", "EVO_FRIENDSHIP_NIGHT"):
                if raw_param != "0":
                    raise WikiGeneratorError(path, f"{sp_const}: unexpected friendship param {raw_param!r}")
                edge["threshold"] = evo_meta["friendshipThreshold"]
                if raw_method == "EVO_FRIENDSHIP_DAY":
                    edge["hours"] = evo_meta["dayHours"]
                elif raw_method == "EVO_FRIENDSHIP_NIGHT":
                    edge["hours"] = evo_meta["nightHours"]
            else:
                if not raw_param.isdigit():
                    raise WikiGeneratorError(path, f"{sp_const}: non-integer param {raw_param!r} for {raw_method}")
                edge["param"] = int(raw_param)
            parsed_list.append(edge)
        evo_by_nat[src_nat] = parsed_list
    return evo_by_nat


def _build_evolution_families(
    nat_ids: list[int],
    evo_to: dict[int, list[dict[str, Any]]],
    evo_from: dict[int, list[dict[str, Any]]],
) -> dict[int, list[int]]:
    """Compute ordered connected evolution chains for every Pokémon 1..386."""
    families: dict[int, list[int]] = {}
    visited_global: set[int] = set()

    for nid in nat_ids:
        if nid in visited_global:
            continue
        # Collect full connected component.
        comp: set[int] = set()
        q: deque[int] = deque([nid])
        while q:
            cur = q.popleft()
            if cur in comp:
                continue
            comp.add(cur)
            for edge in evo_to.get(cur, ()):
                q.append(edge["target"])
            for edge in evo_from.get(cur, ()):
                q.append(edge["source"])

        # Order from roots (nodes with no evo_from) down via BFS.
        roots = sorted(s for s in comp if not evo_from.get(s))
        if not roots:
            roots = [min(comp)]
        ordered: list[int] = []
        seen: set[int] = set()
        bfs = deque(roots)
        while bfs:
            cur = bfs.popleft()
            if cur in seen:
                continue
            seen.add(cur)
            ordered.append(cur)
            for edge in evo_to.get(cur, ()):
                if edge["target"] not in seen:
                    bfs.append(edge["target"])
        for leftover in sorted(comp):
            if leftover not in seen:
                ordered.append(leftover)

        for member in comp:
            families[member] = ordered
            visited_global.add(member)
    return families


def parse_special_mapsec_aliases(path: Path, bugfix_enabled: bool = False) -> dict[str, str]:
    """Parse sRegionMap_SpecialPlaceLocations[][] from src/region_map.c."""
    cleaned = _strip_c_comments(_read_text(path))
    m = re.search(r"sRegionMap_SpecialPlaceLocations\[\]\[2\]\s*=\s*\{(.*?)\};", cleaned, re.S)
    if not m:
        raise WikiGeneratorError(path, "sRegionMap_SpecialPlaceLocations table not found")

    aliases: dict[str, str] = {}
    branch_stack: list[bool] = [True]
    for line_no, raw_line in enumerate(m.group(1).splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        if line == "#ifdef BUGFIX":
            branch_stack.append(bugfix_enabled)
            continue
        if line == "#else":
            if len(branch_stack) < 2:
                raise WikiGeneratorError(path, f"sRegionMap_SpecialPlaceLocations: unmatched #else at line {line_no}")
            branch_stack[-1] = not branch_stack[-1]
            continue
        if line == "#endif":
            if len(branch_stack) < 2:
                raise WikiGeneratorError(path, f"sRegionMap_SpecialPlaceLocations: unmatched #endif at line {line_no}")
            branch_stack.pop()
            continue
        if line.startswith("#"):
            raise WikiGeneratorError(path, f"sRegionMap_SpecialPlaceLocations: unsupported preprocessor {line!r}")
        if not all(branch_stack):
            continue
        m_pair = re.fullmatch(r"\{\s*(MAPSEC_[A-Z0-9_]+)\s*,\s*(MAPSEC_[A-Z0-9_]+)\s*\}\s*,?", line)
        if not m_pair:
            raise WikiGeneratorError(path, f"sRegionMap_SpecialPlaceLocations: unsupported row {line!r}")
        src_ms, dst_ms = m_pair.group(1), m_pair.group(2)
        if src_ms == "MAPSEC_NONE":
            continue
        aliases[src_ms] = dst_ms
    if len(branch_stack) != 1:
        raise WikiGeneratorError(path, "sRegionMap_SpecialPlaceLocations: unclosed preprocessor directive")
    return aliases


def parse_daynight_windows(daynight_h: Path, encounters_c: Path) -> list[dict[str, Any]]:
    """Parse morning/day/night minute thresholds from include/platform/vita_daynight.h."""
    cleaned = _strip_c_comments(_read_text(daynight_h))
    minutes: dict[str, int] = {}
    for m in re.finditer(r"^#define\s+(VITA_DAYNIGHT_[A-Z_]+_MIN)\s+\(([^)]+)\)", cleaned, re.M):
        name, expr = m.group(1), m.group(2)
        # Only allow constant expressions of the form `N * 60` or `N * 60 + M`.
        expr_norm = re.sub(r"(\d+)u\b", r"\1", expr.strip())
        m_hm = re.fullmatch(r"(\d+)\s*\*\s*60(?:\s*\+\s*(\d+))?", expr_norm)
        if not m_hm:
            raise WikiGeneratorError(daynight_h, f"unsupported day/night minute expression {name}={expr!r}")
        minutes[name] = int(m_hm.group(1)) * 60 + (int(m_hm.group(2)) if m_hm.group(2) else 0)

    required = ("VITA_DAYNIGHT_SUNRISE_MIN", "VITA_DAYNIGHT_NOON_START_MIN", "VITA_DAYNIGHT_NIGHT_MIN")
    for req in required:
        if req not in minutes:
            raise WikiGeneratorError(daynight_h, f"missing required constant {req}")

    # Verify VitaEncounters_Phase uses those exact three bounds.
    enc_text = _strip_c_comments(_read_text(encounters_c))
    if not all(req in enc_text for req in required):
        raise WikiGeneratorError(encounters_c, "VitaEncounters_Phase no longer references expected day/night constants")

    sunrise = minutes["VITA_DAYNIGHT_SUNRISE_MIN"]
    noon = minutes["VITA_DAYNIGHT_NOON_START_MIN"]
    night = minutes["VITA_DAYNIGHT_NIGHT_MIN"]

    def _hhmm(total_min: int) -> str:
        total_min = total_min % (24 * 60)
        return f"{total_min // 60:02d}:{total_min % 60:02d}"

    return [
        {
            "id": "morning",
            "range": f"{_hhmm(sunrise)}–{_hhmm(noon - 1)}",
            "label": {"en": "Morning", "es": "Mañana"},
        },
        {
            "id": "day",
            "range": f"{_hhmm(noon)}–{_hhmm(night - 1)}",
            "label": {"en": "Day", "es": "Día"},
        },
        {
            "id": "night",
            "range": f"{_hhmm(night)}–{_hhmm(sunrise - 1)}",
            "label": {"en": "Night", "es": "Noche"},
        },
    ]


def parse_timed_encounter_rules(
    path: Path,
    species_consts: dict[str, int],
    species_to_national: dict[str, int],
) -> list[dict[str, Any]]:
    """Parse sRules ENCOUNTER_RULE(...) entries strictly from src/platform/vita/vita_encounters.c."""
    cleaned = _strip_c_comments(_read_text(path))
    m = re.search(r"sRules\[\]\s*=\s*\{(.*?)\};", cleaned, re.S)
    if not m:
        raise WikiGeneratorError(path, "sRules array not found")

    rules: list[dict[str, Any]] = []
    for line_no, raw_line in enumerate(m.group(1).splitlines(), 1):
        line = raw_line.strip().rstrip(",")
        if not line:
            continue
        m_rule = re.fullmatch(
            r"ENCOUNTER_RULE\(\s*([A-Z0-9_]+)\s*,\s*(\d+)\s*,\s*([A-Z0-9_]+)\s*,\s*([A-Z0-9_]+)\s*,\s*([A-Z0-9_]+)\s*,\s*([A-Z0-9_]+)\s*\)",
            line,
        )
        if not m_rule:
            raise WikiGeneratorError(path, f"sRules row {line_no}: unsupported rule syntax {line!r}")
        route_suffix, slot_str, expected_tok, morning_tok, day_tok, night_tok = m_rule.groups()
        slot_idx = int(slot_str)
        map_const = f"MAP_{route_suffix}"
        resolved_mons: dict[str, int] = {}
        for phase_key, tok in (
            ("expected", expected_tok),
            ("morning", morning_tok),
            ("day", day_tok),
            ("night", night_tok),
        ):
            sp_const = f"SPECIES_{tok}"
            if sp_const not in species_consts or sp_const not in species_to_national:
                raise WikiGeneratorError(path, f"unknown species {sp_const!r} in rule {line!r}")
            resolved_mons[phase_key] = species_to_national[sp_const]
        rules.append(
            {
                "mapConst": map_const,
                "slot": slot_idx,
                "expected": resolved_mons["expected"],
                "morning": resolved_mons["morning"],
                "day": resolved_mons["day"],
                "night": resolved_mons["night"],
            }
        )
    if not rules:
        raise WikiGeneratorError(path, "no ENCOUNTER_RULE entries parsed")
    return rules


def parse_feebas_special(
    wild_c_path: Path,
    area_c_path: Path,
    species_to_national: dict[str, int],
) -> dict[str, Any]:
    """Verify Feebas Route 119 special fishing data from C sources."""
    wc_cleaned = _strip_c_comments(_read_text(wild_c_path))
    m_fb = re.search(
        r"sWildFeebas\s*=\s*\{\s*(\d+)\s*,\s*(\d+)\s*,\s*(SPECIES_[A-Z0-9_]+)\s*\}",
        wc_cleaned,
    )
    if not m_fb:
        raise WikiGeneratorError(wild_c_path, "sWildFeebas definition not found")
    min_lvl, max_lvl, sp_const = int(m_fb.group(1)), int(m_fb.group(2)), m_fb.group(3)
    if sp_const not in species_to_national:
        raise WikiGeneratorError(wild_c_path, f"unknown Feebas species {sp_const!r}")
    area_cleaned = _strip_c_comments(_read_text(area_c_path))
    if "MAP_ROUTE119" not in area_cleaned or "NUM_FEEBAS_SPOTS" not in wc_cleaned:
        raise WikiGeneratorError(area_c_path, "could not verify Feebas Route 119 reference")
    return {
        "mapConst": "MAP_ROUTE119",
        "species": species_to_national[sp_const],
        "min": min_lvl,
        "max": max_lvl,
        "rods": ["old_rod", "good_rod", "super_rod"],
        "special": "feebas_tiles",
    }


def _aggregate_slots(
    slot_rows: list[tuple[int, int, int, int, int]],
) -> list[dict[str, Any]]:
    """Aggregate `(slot_idx, species_nat_id, min_lvl, max_lvl, weight)` rows deterministically."""
    grouped: dict[int, dict[str, Any]] = {}
    for slot_idx, nat_id, min_lvl, max_lvl, weight in slot_rows:
        item = grouped.get(nat_id)
        if item is None:
            grouped[nat_id] = {
                "species": nat_id,
                "min": min_lvl,
                "max": max_lvl,
                "rate": weight,
                "slots": [slot_idx],
            }
        else:
            item["min"] = min(item["min"], min_lvl)
            item["max"] = max(item["max"], max_lvl)
            item["rate"] += weight
            item["slots"].append(slot_idx)
    entries = list(grouped.values())
    entries.sort(key=lambda e: (-e["rate"], e["species"], e["min"]))
    return entries


def _area_sort_key(area: dict[str, Any]) -> tuple[int, int, str]:
    slug = area["slug"]
    if area["category"] == "route":
        return (0, int(slug.removeprefix("route")), slug)
    if area["category"] == "town":
        return (1, 0, area["name"]["en"])
    if area["category"] == "dungeon":
        return (2, 0, area["name"]["en"])
    return (3, 0, area["name"]["en"])


def generate_data(root: Path, source_tag: str = "v0.7", source_commit_override: str | None = None) -> dict[str, Any]:
    """Parse repo data sources and return `(pokedex_payload, hoenn_payload)` plus source stats."""
    if source_commit_override:
        source_commit = source_commit_override
    else:
        try:
            source_commit = subprocess.check_output(
                ["git", "rev-parse", "--short=8", f"{source_tag}^{{commit}}"],
                cwd=root,
                text=True,
                stderr=subprocess.PIPE,
            ).strip()
        except subprocess.CalledProcessError as exc:
            raise WikiGeneratorError(root / ".git", f"cannot resolve git tag {source_tag!r}: {exc.stderr.strip()}") from exc

    species_consts, num_species = parse_species_constants(root / "include/constants/species.h")
    nat_map, hoenn_map, nat_count, hoenn_count = parse_pokedex_constants(root / "include/constants/pokedex.h")
    if nat_count != 386:
        raise WikiGeneratorError(root / "include/constants/pokedex.h", f"expected NATIONAL_DEX_COUNT=386, got {nat_count}")

    species_to_national = parse_species_to_national(root / "src/pokemon.c", species_consts, nat_map, num_species)
    abilities_meta = parse_abilities(root / "include/constants/abilities.h", root / "src/data/text/abilities.h")
    items_meta = parse_evo_items(root / "src/data/items.h")
    raw_names = parse_species_names(root / "src/data/text/species_names.h")
    species_info = parse_species_info(root / "src/data/pokemon/species_info.h", species_to_national, abilities_meta)
    evo_meta = parse_evolution_constants(root / "src/pokemon.c", root / "src/platform/vita/vita_extras.c")
    evo_by_nat = parse_evolutions(root / "src/data/pokemon/evolution.h", species_to_national, evo_meta)

    # Reverse National Dex index -> SPECIES_* and Hoenn ID mapping.
    nat_to_const: dict[int, str] = {}
    for sp_const, nat_id in species_to_national.items():
        if nat_id <= nat_count:
            if nat_id in nat_to_const:
                raise WikiGeneratorError(
                    root / "src/pokemon.c", f"duplicate national dex {nat_id}: {nat_to_const[nat_id]} vs {sp_const}"
                )
            nat_to_const[nat_id] = sp_const

    expected_ids = set(range(1, nat_count + 1))
    if set(nat_to_const) != expected_ids:
        missing = sorted(expected_ids - set(nat_to_const))
        raise WikiGeneratorError(root / "src/pokemon.c", f"missing National Pokédex IDs: {missing[:10]}")

    hoenn_id_by_nat: dict[int, int | None] = {}
    for nat_id, sp_const in nat_to_const.items():
        token = sp_const.removeprefix("SPECIES_")
        h_const = f"HOENN_DEX_{token}"
        h_id = hoenn_map.get(h_const)
        hoenn_id_by_nat[nat_id] = h_id if (h_id is not None and 1 <= h_id <= hoenn_count) else None

    # Build bidirectional evolution links & full connected families.
    evo_to: dict[int, list[dict[str, Any]]] = {nid: list(evo_by_nat.get(nid, [])) for nid in range(1, nat_count + 1)}
    evo_from: dict[int, list[dict[str, Any]]] = {nid: [] for nid in range(1, nat_count + 1)}
    for src_id, edges in evo_to.items():
        for edge in edges:
            rev = {k: v for k, v in edge.items() if k != "target"}
            rev["source"] = src_id
            evo_from[edge["target"]].append(rev)
    families = _build_evolution_families(list(range(1, nat_count + 1)), evo_to, evo_from)

    # Read region map sections, map headers, special aliases, timed rules, and wild encounters.
    rm_path = root / "src/data/region_map/region_map_sections.json"
    rm_json = json.loads(_read_text(rm_path))
    rm_by_id = {s["id"]: s for s in rm_json["map_sections"]}

    special_mapsec_aliases = parse_special_mapsec_aliases(root / "src/region_map.c", bugfix_enabled=False)
    time_windows = parse_daynight_windows(
        root / "include/platform/vita_daynight.h",
        root / "src/platform/vita/vita_encounters.c",
    )
    timed_rules = parse_timed_encounter_rules(
        root / "src/platform/vita/vita_encounters.c",
        species_consts,
        species_to_national,
    )
    feebas_special = parse_feebas_special(
        root / "src/wild_encounter.c",
        root / "src/pokedex_area_screen.c",
        species_to_national,
    )

    map_meta: dict[str, dict[str, Any]] = {}
    for mj_path in sorted((root / "data/maps").glob("*/map.json")):
        mj = json.loads(mj_path.read_text(encoding="utf-8"))
        map_meta[mj["id"]] = mj

    we_path = root / "src/data/wild_encounters.json"
    we_json = json.loads(_read_text(we_path))
    group0 = we_json["wild_encounter_groups"][0]
    if not group0.get("for_maps"):
        raise WikiGeneratorError(we_path, "expected wild_encounter_groups[0].for_maps == true")

    fields_meta = {f["type"]: f for f in group0["fields"]}
    land_weights = fields_meta["land_mons"]["encounter_rates"]
    water_weights = fields_meta["water_mons"]["encounter_rates"]
    rock_weights = fields_meta["rock_smash_mons"]["encounter_rates"]
    fish_weights = fields_meta["fishing_mons"]["encounter_rates"]
    rod_groups = fields_meta["fishing_mons"]["groups"]
    if len(land_weights) != 12 or sum(land_weights) != 100:
        raise WikiGeneratorError(we_path, f"unexpected land_mons rates: {land_weights}")
    if len(water_weights) != 5 or sum(water_weights) != 100:
        raise WikiGeneratorError(we_path, f"unexpected water_mons rates: {water_weights}")
    if len(rock_weights) != 5 or sum(rock_weights) != 100:
        raise WikiGeneratorError(we_path, f"unexpected rock_smash_mons rates: {rock_weights}")

    # Index timed encounter rules by (mapConst, slot) and mark every rule verified against wild_encounters.
    rules_by_map: dict[str, dict[int, dict[str, Any]]] = defaultdict(dict)
    matched_rules: set[tuple[str, int]] = set()
    for r in timed_rules:
        if not (0 <= r["slot"] < len(land_weights)):
            raise WikiGeneratorError(root / "src/platform/vita/vita_encounters.c", f"out-of-range slot {r['slot']} on {r['mapConst']}")
        rules_by_map[r["mapConst"]][r["slot"]] = r

    # Group wild encounters by MAPSEC_* after excluding documented unreachable RS maps.
    areas_by_mapsec: dict[str, dict[str, Any]] = {}
    species_wild: dict[int, list[dict[str, Any]]] = defaultdict(list)

    def _resolve_mon(sp_const: str) -> int:
        if sp_const not in species_to_national:
            raise WikiGeneratorError(we_path, f"unknown encounter species {sp_const!r}")
        nat_id = species_to_national[sp_const]
        if nat_id > nat_count:
            raise WikiGeneratorError(we_path, f"encounter species {sp_const!r} maps outside National Dex 1..{nat_count}")
        return nat_id

    for enc in group0["encounters"]:
        map_const = enc.get("map")
        base_label = enc["base_label"]
        if not map_const or map_const in EXCLUDED_UNUSED_MAPS:
            continue
        if map_const not in map_meta:
            raise WikiGeneratorError(we_path, f"missing map.json for {map_const!r}")
        mapsec = map_meta[map_const]["region_map_section"]
        if mapsec not in MAPSEC_META:
            raise WikiGeneratorError(we_path, f"unmapped region_map_section {mapsec!r} for {map_const!r}")

        ms_info = MAPSEC_META[mapsec]
        area = areas_by_mapsec.get(mapsec)
        if area is None:
            rm_sec = rm_by_id.get(mapsec, {})
            coords = (
                {"x": rm_sec["x"], "y": rm_sec["y"], "w": rm_sec["width"], "h": rm_sec["height"]}
                if "x" in rm_sec
                else None
            )
            parent_ms = special_mapsec_aliases.get(mapsec)
            dexnav_group = None
            if parent_ms and parent_ms != mapsec:
                if parent_ms not in MAPSEC_META:
                    raise WikiGeneratorError(root / "src/region_map.c", f"unmapped special parent {parent_ms!r}")
                pmeta = MAPSEC_META[parent_ms]
                dexnav_group = {"slug": pmeta["slug"], "name": {"en": pmeta["en"], "es": pmeta["es"]}}

            area = {
                "slug": ms_info["slug"],
                "mapsec": mapsec,
                "category": ms_info["category"],
                "name": {"en": ms_info["en"], "es": ms_info["es"]},
                "coords": coords,
                "dexnavGroup": dexnav_group,
                "linkedSpecialAreas": [],
                "relatedEvents": [],
                "speciesIds": [],
                "submaps": [],
                "_species_set": set(),
            }
            areas_by_mapsec[mapsec] = area

        # Determine submap display name (falls back to area name only for single-map routes/towns matching ^gRoute\d+$ or exact area).
        if base_label in SUBMAP_LABELS:
            submap_name = SUBMAP_LABELS[base_label]
        elif re.fullmatch(r"g(?:Route\d+|DewfordTown|EverGrandeCity|LilycoveCity|MossdeepCity|PacifidlogTown|PetalburgCity|SlateportCity|SootopolisCity|FieryPath|JaggedPass|PetalburgWoods|RusturfTunnel|DesertUnderpass|Underwater_Route\d+)", base_label):
            submap_name = {"en": ms_info["en"], "es": ms_info["es"]}
        else:
            raise WikiGeneratorError(we_path, f"missing bilingual SUBMAP_LABELS entry for {base_label!r}")

        submap_special: str | None = None
        if base_label == "gAlteringCave1":
            submap_special = "altering_cave_default"
        elif base_label.startswith("gAlteringCave"):
            submap_special = "altering_cave_gift"
        elif base_label == "gRoute130":
            submap_special = "mirage_island"

        submap_encounters: dict[str, Any] = {}

        # 1. Land encounters (+ exact Vita timed slot overlay where matched).
        if "land_mons" in enc:
            land_block = enc["land_mons"]
            mons = land_block["mons"]
            if len(mons) != len(land_weights):
                raise WikiGeneratorError(we_path, f"{base_label}: expected {len(land_weights)} land_mons slots, got {len(mons)}")
            map_rules = rules_by_map.get(map_const, {})
            timed_modified = False

            phase_rows: dict[str, list[tuple[int, int, int, int, int]]] = {
                "base": [],
                "morning": [],
                "day": [],
                "night": [],
            }
            per_species_phase: dict[int, dict[str, list[tuple[int, int, int]]]] = defaultdict(lambda: defaultdict(list))

            for slot_idx, slot_mon in enumerate(mons):
                base_nat = _resolve_mon(slot_mon["species"])
                min_lvl = int(slot_mon["min_level"])
                max_lvl = int(slot_mon["max_level"])
                weight = land_weights[slot_idx]
                matched_rules_key = (map_const, slot_idx)
                rule = map_rules.get(slot_idx)
                if rule is not None:
                    matched_rules.add(matched_rules_key)
                # Mirror VitaEncounters_Resolve: apply override only when expectedSpecies matches original.
                if rule is not None and rule["expected"] == base_nat:
                    if len({base_nat, rule["morning"], rule["day"], rule["night"]}) > 1:
                        timed_modified = True
                    m_nat, d_nat, n_nat = rule["morning"], rule["day"], rule["night"]
                else:
                    m_nat = d_nat = n_nat = base_nat

                for p_key, p_nat in (("base", base_nat), ("morning", m_nat), ("day", d_nat), ("night", n_nat)):
                    phase_rows[p_key].append((slot_idx, p_nat, min_lvl, max_lvl, weight))
                    per_species_phase[p_nat][p_key].append((min_lvl, max_lvl, weight))
                    area["_species_set"].add(p_nat)

            base_entries = _aggregate_slots(phase_rows["base"])
            if timed_modified:
                submap_encounters["land"] = {
                    "rate": land_block["encounter_rate"],
                    "timedModified": True,
                    "base": base_entries,
                    "timed": {
                        "morning": _aggregate_slots(phase_rows["morning"]),
                        "day": _aggregate_slots(phase_rows["day"]),
                        "night": _aggregate_slots(phase_rows["night"]),
                    },
                }
            else:
                submap_encounters["land"] = {
                    "rate": land_block["encounter_rate"],
                    "timedModified": False,
                    "entries": base_entries,
                }

            for nat_id, pdict in per_species_phase.items():
                summary_phases: dict[str, dict[str, int]] = {}
                for p_key in ("base", "morning", "day", "night"):
                    rows = pdict.get(p_key)
                    if rows:
                        summary_phases[p_key] = {
                            "rate": sum(r[2] for r in rows),
                            "min": min(r[0] for r in rows),
                            "max": max(r[1] for r in rows),
                        }
                if (
                    len(summary_phases) == 4
                    and summary_phases["base"] == summary_phases["morning"] == summary_phases["day"] == summary_phases["night"]
                ):
                    phases_payload: dict[str, Any] = {"all": summary_phases["base"]}
                    slot_timed = False
                else:
                    phases_payload = summary_phases
                    slot_timed = True
                species_wild[nat_id].append(
                    {
                        "area": area["slug"],
                        "submap": base_label,
                        "method": "land",
                        "rod": None,
                        "special": "mirage_island" if map_const == "MAP_ROUTE130" else (
                            "altering_cave_gift" if submap_special == "altering_cave_gift" else (
                                "altering_cave_default" if submap_special == "altering_cave_default" else None
                            )
                        ),
                        "timedModified": slot_timed,
                        "phases": phases_payload,
                    }
                )

        # 2. Water / Surf encounters (unchanged by timed encounters).
        if "water_mons" in enc:
            w_block = enc["water_mons"]
            mons = w_block["mons"]
            if len(mons) != len(water_weights):
                raise WikiGeneratorError(we_path, f"{base_label}: unexpected water_mons count {len(mons)}")
            rows: list[tuple[int, int, int, int, int]] = []
            for idx, sm in enumerate(mons):
                nat_id = _resolve_mon(sm["species"])
                rows.append((idx, nat_id, int(sm["min_level"]), int(sm["max_level"]), water_weights[idx]))
                area["_species_set"].add(nat_id)
            agg = _aggregate_slots(rows)
            submap_encounters["water"] = {"rate": w_block["encounter_rate"], "entries": agg}
            for e in agg:
                species_wild[e["species"]].append(
                    {
                        "area": area["slug"],
                        "submap": base_label,
                        "method": "water",
                        "rod": None,
                        "special": None,
                        "timedModified": False,
                        "phases": {"all": {"rate": e["rate"], "min": e["min"], "max": e["max"]}},
                    }
                )

        # 3. Rock Smash encounters (unchanged by timed encounters).
        if "rock_smash_mons" in enc:
            r_block = enc["rock_smash_mons"]
            mons = r_block["mons"]
            if len(mons) != len(rock_weights):
                raise WikiGeneratorError(we_path, f"{base_label}: unexpected rock_smash_mons count {len(mons)}")
            rows = []
            for idx, sm in enumerate(mons):
                nat_id = _resolve_mon(sm["species"])
                rows.append((idx, nat_id, int(sm["min_level"]), int(sm["max_level"]), rock_weights[idx]))
                area["_species_set"].add(nat_id)
            agg = _aggregate_slots(rows)
            submap_encounters["rock"] = {"rate": r_block["encounter_rate"], "entries": agg}
            for e in agg:
                species_wild[e["species"]].append(
                    {
                        "area": area["slug"],
                        "submap": base_label,
                        "method": "rock",
                        "rod": None,
                        "special": None,
                        "timedModified": False,
                        "phases": {"all": {"rate": e["rate"], "min": e["min"], "max": e["max"]}},
                    }
                )

        # 4. Fishing encounters split strictly by rod group indices (`old_rod`, `good_rod`, `super_rod`).
        if "fishing_mons" in enc:
            f_block = enc["fishing_mons"]
            mons = f_block["mons"]
            if len(mons) != len(fish_weights):
                raise WikiGeneratorError(we_path, f"{base_label}: unexpected fishing_mons count {len(mons)}")
            fishing_payload: dict[str, Any] = {"rate": f_block["encounter_rate"]}
            for rod_name in ("old_rod", "good_rod", "super_rod"):
                slot_indices = rod_groups[rod_name]
                rod_sum = sum(fish_weights[idx] for idx in slot_indices)
                if rod_sum != 100:
                    raise WikiGeneratorError(we_path, f"fishing group {rod_name} weight sum={rod_sum}, expected 100")
                rows = []
                for idx in slot_indices:
                    sm = mons[idx]
                    nat_id = _resolve_mon(sm["species"])
                    rows.append((idx, nat_id, int(sm["min_level"]), int(sm["max_level"]), fish_weights[idx]))
                    area["_species_set"].add(nat_id)
                agg = _aggregate_slots(rows)
                fishing_payload[rod_name] = agg
                for e in agg:
                    species_wild[e["species"]].append(
                        {
                            "area": area["slug"],
                            "submap": base_label,
                            "method": "fishing",
                            "rod": rod_name,
                            "special": None,
                            "timedModified": False,
                            "phases": {"all": {"rate": e["rate"], "min": e["min"], "max": e["max"]}},
                        }
                    )
            submap_encounters["fishing"] = fishing_payload

        # 5. Special in-code Route 119 Feebas tile encounter from src/wild_encounter.c.
        if map_const == feebas_special["mapConst"]:
            fb_id = feebas_special["species"]
            area["_species_set"].add(fb_id)
            submap_encounters["specialFishing"] = [
                {
                    "species": fb_id,
                    "min": feebas_special["min"],
                    "max": feebas_special["max"],
                    "rods": list(feebas_special["rods"]),
                    "special": "feebas_tiles",
                }
            ]
            for rod_name in feebas_special["rods"]:
                species_wild[fb_id].append(
                    {
                        "area": area["slug"],
                        "submap": base_label,
                        "method": "fishing",
                        "rod": rod_name,
                        "special": "feebas_tiles",
                        "timedModified": False,
                        "phases": {"all": {"rate": 50, "min": feebas_special["min"], "max": feebas_special["max"]}},
                    }
                )

        area["submaps"].append(
            {
                "id": base_label,
                "name": submap_name,
                "special": submap_special,
                "encounters": submap_encounters,
            }
        )

    # Fail loudly if any timed rule in vita_encounters.c failed to match an active wild_encounters map/slot.
    expected_rules = {(r["mapConst"], r["slot"]) for r in timed_rules}
    unmatched = sorted(expected_rules - matched_rules)
    if unmatched:
        raise WikiGeneratorError(
            root / "src/platform/vita/vita_encounters.c",
            f"timed encounter rules did not match wild_encounters.json: {unmatched}",
        )

    # Wire CorrectSpecialMapSecId parent -> special child links cleanly.
    slug_to_area = {a["slug"]: a for a in areas_by_mapsec.values()}
    for area in areas_by_mapsec.values():
        if area["dexnavGroup"] and area["dexnavGroup"]["slug"] in slug_to_area:
            parent_area = slug_to_area[area["dexnavGroup"]["slug"]]
            if area["slug"] not in parent_area["linkedSpecialAreas"]:
                parent_area["linkedSpecialAreas"].append(area["slug"])
    for area in areas_by_mapsec.values():
        area["linkedSpecialAreas"].sort()

    # Cross-link postgame events from web/wiki/data/events.json without touching non-event data.
    events_path = root / "web/wiki/data/events.json"
    species_events: dict[int, list[str]] = defaultdict(list)
    species_event_partners: dict[int, list[str]] = defaultdict(list)
    if events_path.is_file():
        events_json = json.loads(events_path.read_text(encoding="utf-8"))
        for ev in events_json.get("events", []):
            ev_id = ev["id"]
            for sid in ev.get("speciesIds", []):
                if sid not in nat_to_const:
                    raise WikiGeneratorError(events_path, f"event {ev_id!r} references invalid speciesId {sid}")
                if ev_id not in species_events[sid]:
                    species_events[sid].append(ev_id)
            for sid in ev.get("partySpeciesIds", []):
                if sid not in nat_to_const:
                    raise WikiGeneratorError(events_path, f"event {ev_id!r} references invalid partySpeciesId {sid}")
                if ev_id not in species_event_partners[sid]:
                    species_event_partners[sid].append(ev_id)
            for mc in ev.get("mapIds", []):
                if mc in map_meta:
                    ms = map_meta[mc]["region_map_section"]
                    if ms in areas_by_mapsec and ev_id not in areas_by_mapsec[ms]["relatedEvents"]:
                        areas_by_mapsec[ms]["relatedEvents"].append(ev_id)

    # Validate mechanics.json species references stay aligned.
    mechanics_path = root / "web/wiki/data/mechanics.json"
    if mechanics_path.is_file():
        mech_json = json.loads(mechanics_path.read_text(encoding="utf-8"))
        for sec in mech_json.get("sections", []):
            for hl in sec.get("highlights", []):
                sid = hl.get("speciesId")
                if sid is not None and sid not in nat_to_const:
                    raise WikiGeneratorError(mechanics_path, f"mechanic highlight references invalid speciesId {sid}")

    # Assemble sorted 386 species entries.
    method_order = {"land": 0, "water": 1, "rock": 2, "fishing": 3}
    rod_order = {None: 0, "old_rod": 1, "good_rod": 2, "super_rod": 3}

    species_list: list[dict[str, Any]] = []
    used_slugs: set[str] = set()
    for nat_id in range(1, nat_count + 1):
        sp_const = nat_to_const[nat_id]
        raw_name = raw_names.get(sp_const)
        if not raw_name:
            raise WikiGeneratorError(root / "src/data/text/species_names.h", f"missing name for {sp_const}")
        display_name = format_species_name(sp_const, raw_name)
        slug = make_slug(display_name)
        if not slug or slug in used_slugs:
            raise WikiGeneratorError(root / "src/data/text/species_names.h", f"slug collision/empty for {sp_const}: {slug!r}")
        used_slugs.add(slug)

        info = species_info.get(sp_const)
        if not info:
            raise WikiGeneratorError(root / "src/data/pokemon/species_info.h", f"missing species_info for {sp_const}")

        wild_rows = sorted(
            species_wild.get(nat_id, []),
            key=lambda w: (w["area"], method_order[w["method"]], rod_order[w["rod"]], w["submap"]),
        )

        entry: dict[str, Any] = {
            "id": nat_id,
            "hoennId": hoenn_id_by_nat[nat_id],
            "slug": slug,
            "const": sp_const,
            "name": {"en": display_name, "es": display_name},
            "types": info["types"],
            "abilities": info["abilities"],
            "stats": info["stats"],
            "catchRate": info["catchRate"],
            "gender": info["gender"],
            "evolutionsTo": evo_to.get(nat_id, []),
            "evolutionsFrom": evo_from.get(nat_id, []),
            "family": families[nat_id],
            "wild": wild_rows,
            "events": species_events.get(nat_id, []),
        }
        aliases = build_species_aliases(sp_const, display_name)
        if aliases:
            entry["aliases"] = aliases
        if nat_id in species_event_partners:
            entry["eventPartners"] = species_event_partners[nat_id]
        species_list.append(entry)

    # Finalize sorted areas and natural floor order for multi-room dungeons.
    def _submap_sort_key(submap: dict[str, Any]) -> tuple[int, str]:
        sid = submap["id"]
        if "Entrance" in sid:
            return (0, sid)
        m_floor = re.search(r"_(\d+)F(?:_(\d+)R)?$", sid)
        if m_floor:
            return (10 + int(m_floor.group(1)), f"{int(m_floor.group(2) or 0):02d}_{sid}")
        m_bfloor = re.search(r"_B(\d+)F(?:_(\d+)R)?$", sid)
        if m_bfloor:
            return (30 + int(m_bfloor.group(1)), f"{int(m_bfloor.group(2) or 0):02d}_{sid}")
        if "Exterior" in sid:
            return (50, sid)
        if "Summit" in sid:
            return (51, sid)
        if "Stevens" in sid:
            return (55, sid)
        return (60, sid)

    areas_list: list[dict[str, Any]] = []
    for area in areas_by_mapsec.values():
        area["speciesIds"] = sorted(area.pop("_species_set"))
        area["relatedEvents"].sort()
        area["submaps"].sort(key=_submap_sort_key)
        areas_list.append(area)
    areas_list.sort(key=_area_sort_key)

    baseline = {"sourceTag": source_tag, "sourceCommit": source_commit}
    pokedex_payload = {
        "schemaVersion": SCHEMA_VERSION,
        "baseline": baseline,
        "count": len(species_list),
        "evolutionMeta": evo_meta,
        "types": {v["id"]: {"en": v["en"], "es": v["es"]} for v in TYPES.values()},
        "abilities": {v["id"]: {"en": v["en"], "es": v["es"]} for v in abilities_meta.values()},
        "items": {v["id"]: {"en": v["en"], "es": v["es"]} for v in items_meta.values()},
        "species": species_list,
    }
    hoenn_payload = {
        "schemaVersion": SCHEMA_VERSION,
        "baseline": baseline,
        "count": len(areas_list),
        "timeWindows": time_windows,
        "methodWeights": {
            "land": land_weights,
            "water": water_weights,
            "rock": rock_weights,
            "fishing": fish_weights,
            "fishingGroups": rod_groups,
        },
        "areas": areas_list,
    }
    return {"pokedex": pokedex_payload, "hoenn": hoenn_payload}


def _dump_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Pokédex and Hoenn wiki JSON files from C/JSON repo sources.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2], help="Repository root path")
    parser.add_argument("--source-tag", default="v0.7", help="Git tag recorded in baseline metadata (default: v0.7)")
    parser.add_argument("--source-commit", default=None, help="Explicit source commit hash override")
    parser.add_argument("--check", action="store_true", help="Verify existing JSON files match freshly generated output")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    data = generate_data(root, source_tag=args.source_tag, source_commit_override=args.source_commit)

    outputs = {
        root / "web/wiki/data/pokedex.json": _dump_json(data["pokedex"]),
        root / "web/wiki/data/hoenn.json": _dump_json(data["hoenn"]),
    }

    if args.check:
        mismatches: list[str] = []
        for out_path, expected_text in outputs.items():
            if not out_path.is_file():
                mismatches.append(f"missing {out_path}")
                continue
            actual_text = out_path.read_text(encoding="utf-8")
            if actual_text != expected_text:
                mismatches.append(f"out of date: {out_path}")
        if mismatches:
            for msg in mismatches:
                print(f"ERROR: {msg}", file=sys.stderr)
            return 1
        print(
            f"OK: verified {len(data['pokedex']['species'])} species and {len(data['hoenn']['areas'])} Hoenn areas match disk."
        )
        return 0

    for out_path, text in outputs.items():
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8", newline="\n")
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
        print(f"Wrote {out_path.relative_to(root)} ({len(text.encode('utf-8'))} bytes, sha256:{digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
