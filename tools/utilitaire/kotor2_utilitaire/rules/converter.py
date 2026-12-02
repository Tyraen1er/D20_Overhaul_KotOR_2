"""Conversion bidirectionnelle Vanilla ↔ D20-Overhaul (dons, pouvoirs et objets custom D3)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import GFFStruct, read_gff

from ..saves.models import CharacterRecord, SaveProfile
from .loader import Ruleset
from .reconstructor import CharacterBuild, reconstruct_character_build

CUSTOM_ITEM_PREFIXES: tuple[str, ...] = ("ov1m_", "ov_crys_", "ov_hide_", "ov_gam_")


@dataclass(slots=True)
class ConvertedItemEntry:
    location: str  # ex. "Inventaire partagé" ou "Équipé (Ilmiane)"
    old_resref: str
    new_resref: str
    item_name: str


@dataclass(slots=True)
class RemovedItemEntry:
    location: str
    resref: str
    item_name: str
    refund_gold: int


@dataclass
class ItemConversionReport:
    """Rapport des objets custom convertis / supprimés avec remboursement en crédits (D3)."""

    converted: list[ConvertedItemEntry] = field(default_factory=list)
    removed: list[RemovedItemEntry] = field(default_factory=list)

    @property
    def total_gold_refund(self) -> int:
        return sum(r.refund_gold for r in self.removed)

    @property
    def has_changes(self) -> bool:
        return bool(self.converted or self.removed)


def convert_character_build(
    char: CharacterRecord,
    source_ruleset: Ruleset,
    target_ruleset: Ruleset,
) -> CharacterBuild:
    """Convertit un personnage d'un profil (`source_ruleset`) vers `target_ruleset`.

    - Reconstruit d'abord le personnage dans son profil source (ce qui préserve
      automatiquement le niveau exact de prise de la classe de prestige via `LvlStatList`).
    - Réévalue ensuite niveau par niveau tous les dons et pouvoirs dans `target_ruleset` :
      les choix valides sont conservés ; les dons/pouvoirs non convertibles sont retirés
      et laissent des créneaux libres (en suspens) soumis à l'utilisateur.
    """
    build = reconstruct_character_build(char, source_ruleset)

    # Retirer les dons/pouvoirs custom incompatibles de preserved_extra_*
    clean_extra_feats: list[int] = []
    for fid in build.preserved_extra_feats:
        if fid in target_ruleset.feats:
            fdef = target_ruleset.feats[fid]
            # Si c'est un don désactivé dans le profil cible, ne pas le garder en secret
            if any(v in (0, 1, 3) for v in fdef.class_list.values()):
                clean_extra_feats.append(fid)
    build.preserved_extra_feats = clean_extra_feats

    build.preserved_extra_spells = [
        sid for sid in build.preserved_extra_spells if sid in target_ruleset.spells
    ]

    # Valider niveau par niveau dans target_ruleset
    for i, lb in enumerate(build.levels):
        owned_f = build.owned_feats_before(i, target_ruleset)
        bab = target_ruleset.compute_bab(build.class_levels_up_to(i))
        abil = build.abilities_at(i)
        quota_f = build.feat_quota(i, target_ruleset)

        kept_feats: list[int] = []
        for fid in lb.chosen_feats:
            if len(kept_feats) >= quota_f:
                old_name = (
                    source_ruleset.feats[fid].name
                    if fid in source_ruleset.feats
                    else f"#{fid}"
                )
                lb.pending_feat_notes.append(f"{old_name} (quota dépassé)")
                continue
            ok, reason = target_ruleset.is_feat_selectable(
                fid,
                class_id=lb.class_id,
                char_level=lb.level,
                bab=bab,
                abilities=abil,
                owned_feats=owned_f | set(kept_feats),
            )
            if ok:
                kept_feats.append(fid)
            else:
                old_name = (
                    source_ruleset.feats[fid].name
                    if fid in source_ruleset.feats
                    else f"#{fid}"
                )
                lb.pending_feat_notes.append(f"{old_name} ({reason})")
        lb.chosen_feats = kept_feats

        owned_p = build.owned_spells_before(i)
        quota_p = build.power_quota(i, target_ruleset)
        kept_spells: list[int] = []
        for sid in lb.chosen_spells:
            if len(kept_spells) >= quota_p:
                old_name = (
                    source_ruleset.spells[sid].name
                    if sid in source_ruleset.spells
                    else f"#{sid}"
                )
                lb.pending_spell_notes.append(f"{old_name} (quota dépassé)")
                continue
            ok, reason = target_ruleset.is_spell_selectable(
                sid,
                class_id=lb.class_id,
                char_level=lb.level,
                owned_spells=owned_p | set(kept_spells),
            )
            if ok:
                kept_spells.append(sid)
            else:
                old_name = (
                    source_ruleset.spells[sid].name
                    if sid in source_ruleset.spells
                    else f"#{sid}"
                )
                lb.pending_spell_notes.append(f"{old_name} ({reason})")
        lb.chosen_spells = kept_spells

    return build


def is_custom_overhaul_item(resref: str) -> bool:
    return resref.strip().lower().startswith(CUSTOM_ITEM_PREFIXES)


def _item_display_name(item_struct: GFFStruct, fallback: str) -> str:
    if item_struct.exists("LocalizedName"):
        loc = item_struct.get_locstring("LocalizedName")
        if loc is not None and hasattr(loc, "values"):
            for val in loc.values():
                if isinstance(val, str) and val.strip():
                    return val.strip()
    return fallback


def _item_purchase_price(item_struct: GFFStruct) -> int:
    cost = int(item_struct.acquire("Cost", 0))
    add_cost = int(item_struct.acquire("AddCost", 0))
    stack = max(1, int(item_struct.acquire("StackSize", 1)))
    total = (cost + add_cost) * stack
    return max(0, total)


def scan_custom_items_for_vanilla(
    save_dir: Path,
    last_module: str,
    swap_map: dict[str, str],
) -> ItemConversionReport:
    """Scanne en lecture seule l'inventaire partagé et l'équipement des personnages
    pour préparer le rapport de conversion/remboursement `D20-Overhaul → Vanilla`.
    """
    report = ItemConversionReport()
    sav = read_erf(save_dir / "SAVEGAME.sav")

    def _inspect_list(item_list, location: str) -> None:
        if item_list is None:
            return
        for it in item_list:
            resref = str(it.acquire("TemplateResRef", "")).strip().lower()
            if not is_custom_overhaul_item(resref):
                continue
            name = _item_display_name(it, resref)
            if resref in swap_map:
                report.converted.append(
                    ConvertedItemEntry(
                        location=location,
                        old_resref=resref,
                        new_resref=swap_map[resref],
                        item_name=name,
                    )
                )
            else:
                report.removed.append(
                    RemovedItemEntry(
                        location=location,
                        resref=resref,
                        item_name=name,
                        refund_gold=_item_purchase_price(it),
                    )
                )

    # 1. Inventaire partagé (inventory.res)
    inv_res = next(
        (r for r in sav if str(r.resref).lower() == "inventory" and r.restype.extension == "res"),
        None,
    )
    if inv_res is not None:
        inv_root = read_gff(inv_res.data).root
        if inv_root.exists("ItemList"):
            _inspect_list(inv_root.get_list("ItemList"), "Inventaire partagé")

    # 2. Équipement du PC dans <LASTMODULE>.sav -> Module.ifo
    if last_module:
        mod_res = next(
            (
                r
                for r in sav
                if str(r.resref).lower() == last_module.lower()
                and r.restype.extension == "sav"
            ),
            None,
        )
        if mod_res is not None:
            mod_erf = read_erf(mod_res.data)
            ifo_res = next((r for r in mod_erf if r.restype.extension == "ifo"), None)
            if ifo_res is not None:
                ifo_root = read_gff(ifo_res.data).root
                if ifo_root.exists("Mod_PlayerList"):
                    pl = ifo_root.get_list("Mod_PlayerList")
                    if pl and len(pl) > 0 and pl[0].exists("Equip_ItemList"):
                        _inspect_list(pl[0].get_list("Equip_ItemList"), "Équipement (Exilé)")

    # 3. Équipement des compagnons (availnpc*.utc)
    for res in sav:
        if res.restype.extension == "utc" and str(res.resref).lower().startswith("availnpc"):
            root = read_gff(res.data).root
            if root.exists("Equip_ItemList"):
                _inspect_list(root.get_list("Equip_ItemList"), f"Équipement ({res.resref})")

    return report
