"""Modèle de build niveau par niveau, reconstruction LvlStatList + repli déterministe."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..saves.models import CharacterRecord
from .loader import (
    PC_ABILITY_POINT_BUY_BUDGET,
    Ruleset,
    total_ability_point_buy,
)

ABILITY_NAMES: tuple[str, ...] = ("Str", "Dex", "Con", "Int", "Wis", "Cha")
NUM_SKILLS = 8


@dataclass
class LevelBuild:
    """Choix d'un personnage pour un niveau donné (1-based)."""

    level: int
    class_id: int
    ability_inc: int | None = None  # 0..5 sur les niveaux 4, 8, 12...
    skill_ranks: list[int] = field(default_factory=lambda: [0] * NUM_SKILLS)
    chosen_feats: list[int] = field(default_factory=list)
    chosen_spells: list[int] = field(default_factory=list)
    pending_feat_notes: list[str] = field(default_factory=list)
    pending_spell_notes: list[str] = field(default_factory=list)


@dataclass
class CharacterBuild:
    """Représentation éditable complète d'un personnage du niveau 1 au niveau cible."""

    slot_id: str
    is_pc: bool
    npc_index: int | None
    name: str
    original_name: str
    source_location: str
    experience: int  # JAMAIS modifié lors d'un respec (même si le niveau change)
    base_abilities: dict[str, int]
    ability_budget: int = PC_ABILITY_POINT_BUY_BUDGET
    levels: list[LevelBuild] = field(default_factory=list)
    preserved_extra_feats: list[int] = field(default_factory=list)
    preserved_extra_spells: list[int] = field(default_factory=list)
    _truncated_cache: list[LevelBuild] = field(default_factory=list, repr=False)

    @property
    def total_level(self) -> int:
        return len(self.levels)

    def class_levels_up_to(self, level_idx: int) -> dict[int, int]:
        """Compte les niveaux par classe de 0 jusqu'à `level_idx` inclus."""
        counts: dict[int, int] = {}
        for lb in self.levels[: level_idx + 1]:
            counts[lb.class_id] = counts.get(lb.class_id, 0) + 1
        return counts

    def class_level_at(self, level_idx: int) -> int:
        """Retourne le niveau atteint dans la classe choisie à `level_idx`."""
        cid = self.levels[level_idx].class_id
        return self.class_levels_up_to(level_idx).get(cid, 1)

    def abilities_at(self, level_idx: int) -> dict[str, int]:
        """Caractéristiques effectives à `level_idx` (base + augmentations 4/8/12...)."""
        abil = dict(self.base_abilities)
        for lb in self.levels[: level_idx + 1]:
            if lb.ability_inc is not None and 0 <= lb.ability_inc < len(ABILITY_NAMES):
                key = ABILITY_NAMES[lb.ability_inc]
                abil[key] = abil.get(key, 10) + 1
        return abil

    def cumulative_skills_up_to(self, level_idx: int) -> list[int]:
        totals = [0] * NUM_SKILLS
        for lb in self.levels[: level_idx + 1]:
            for i in range(min(NUM_SKILLS, len(lb.skill_ranks))):
                totals[i] += lb.skill_ranks[i]
        return totals

    def auto_granted_feats_at(self, level_idx: int, ruleset: Ruleset) -> list[int]:
        cid = self.levels[level_idx].class_id
        clvl = self.class_level_at(level_idx)
        return ruleset.auto_granted_feats(cid, clvl, self.is_pc)

    def owned_feats_before(self, level_idx: int, ruleset: Ruleset) -> set[int]:
        """Tous les dons déjà acquis avant les choix manuels de `level_idx`
        (inclut les dons auto-accordés jusqu'à `level_idx` inclus).
        """
        owned: set[int] = set(self.preserved_extra_feats)
        for i in range(level_idx + 1):
            owned.update(self.auto_granted_feats_at(i, ruleset))
            if i < level_idx:
                owned.update(self.levels[i].chosen_feats)
        return owned

    def owned_spells_before(self, level_idx: int) -> set[int]:
        owned: set[int] = set(self.preserved_extra_spells)
        for i in range(level_idx):
            owned.update(self.levels[i].chosen_spells)
        return owned

    def feat_quota(self, level_idx: int, ruleset: Ruleset) -> int:
        return ruleset.feat_slots_for_level(
            self.levels[level_idx].class_id, self.class_level_at(level_idx)
        )

    def power_quota(self, level_idx: int, ruleset: Ruleset) -> int:
        # Dans KotOR 2, l'Exilé commence coupé de la Force sur Péragus : l'écran de création
        # (niveau de personnage 1) ne donne aucun pouvoir à choisir (même si classpowergain.2da
        # ligne 1 > 0, utilisée uniquement quand un compagnon se multiclasse Jedi au niv. > 1).
        if self.is_pc and level_idx == 0:
            return 0
        return ruleset.power_slots_for_level(
            self.levels[level_idx].class_id, self.class_level_at(level_idx)
        )

    def remaining_feat_slots(self, level_idx: int, ruleset: Ruleset) -> int:
        return max(0, self.feat_quota(level_idx, ruleset) - len(self.levels[level_idx].chosen_feats))

    def remaining_power_slots(self, level_idx: int, ruleset: Ruleset) -> int:
        return max(0, self.power_quota(level_idx, ruleset) - len(self.levels[level_idx].chosen_spells))

    def remaining_ability_points(self) -> int:
        """Points de caractéristiques de base restants au niveau 1 (budget point-buy)."""
        return self.ability_budget - total_ability_point_buy(self.base_abilities)

    def skill_budget_at(self, level_idx: int, ruleset: Ruleset) -> int:
        """Points de compétences disponibles à ce niveau (inclut le reliquat du niveau précédent)."""
        carry = 0
        for i in range(level_idx + 1):
            lb = self.levels[i]
            abil = self.abilities_at(i)
            gained = ruleset.skill_points_for_level(lb.class_id, lb.level, abil["Int"])
            total_avail = carry + gained
            owned_before = self.owned_feats_before(i, ruleset)
            spent = 0
            for s_idx, inc in enumerate(lb.skill_ranks):
                cost = 1 if ruleset.is_class_skill(lb.class_id, s_idx, owned_before) else 2
                spent += inc * cost
            if i == level_idx:
                return total_avail - spent
            carry = max(0, total_avail - spent)
        return 0

    def select_feat(self, level_idx: int, feat_id: int) -> list[int]:
        """Ajoute un don au niveau `level_idx` et applique la règle de cascade (D3) :
        si `feat_id` avait été choisi à un niveau ultérieur, il en est retiré pour
        y libérer un choix supplémentaire. Retourne les numéros de niveaux (1-based) affectés.
        """
        lb = self.levels[level_idx]
        if feat_id not in lb.chosen_feats:
            lb.chosen_feats.append(feat_id)
        cascaded: list[int] = []
        for later_idx in range(level_idx + 1, len(self.levels)):
            later = self.levels[later_idx]
            if feat_id in later.chosen_feats:
                later.chosen_feats.remove(feat_id)
                cascaded.append(later.level)
        return cascaded

    def unselect_feat(self, level_idx: int, feat_id: int) -> None:
        lb = self.levels[level_idx]
        if feat_id in lb.chosen_feats:
            lb.chosen_feats.remove(feat_id)

    def select_spell(self, level_idx: int, spell_id: int) -> list[int]:
        """Ajoute un pouvoir au niveau `level_idx` avec la même règle de cascade."""
        lb = self.levels[level_idx]
        if spell_id not in lb.chosen_spells:
            lb.chosen_spells.append(spell_id)
        cascaded: list[int] = []
        for later_idx in range(level_idx + 1, len(self.levels)):
            later = self.levels[later_idx]
            if spell_id in later.chosen_spells:
                later.chosen_spells.remove(spell_id)
                cascaded.append(later.level)
        return cascaded

    def unselect_spell(self, level_idx: int, spell_id: int) -> None:
        lb = self.levels[level_idx]
        if spell_id in lb.chosen_spells:
            lb.chosen_spells.remove(spell_id)

    def set_target_level(self, new_level: int) -> None:
        """Ajuste le niveau cible (1..50) sans jamais modifier `experience`."""
        new_level = max(1, min(50, new_level))
        cur = len(self.levels)
        if new_level == cur:
            return
        if new_level < cur:
            removed = self.levels[new_level:]
            self._truncated_cache = removed + self._truncated_cache
            self.levels = self.levels[:new_level]
        else:
            last_cid = self.levels[-1].class_id if self.levels else 3
            while len(self.levels) < new_level:
                next_lvl = len(self.levels) + 1
                if self._truncated_cache and self._truncated_cache[0].level == next_lvl:
                    self.levels.append(self._truncated_cache.pop(0))
                else:
                    self._truncated_cache.clear()
                    self.levels.append(
                        LevelBuild(
                            level=next_lvl,
                            class_id=last_cid,
                            ability_inc=(0 if next_lvl % 4 == 0 else None),
                        )
                    )

    def levels_with_pending_choices(self, ruleset: Ruleset) -> list[int]:
        """Retourne les indices (0-based) des niveaux ayant des dons ou pouvoirs à choisir."""
        pending: list[int] = []
        for i in range(len(self.levels)):
            if (
                self.remaining_feat_slots(i, ruleset) > 0
                or self.remaining_power_slots(i, ruleset) > 0
            ):
                pending.append(i)
        return pending

    def final_summary(self, ruleset: Ruleset) -> dict[str, object]:
        """Calcule l'état final complet du personnage prêt à être écrit dans le `.utc`."""
        final_idx = len(self.levels) - 1
        final_abilities = self.abilities_at(final_idx)
        con_mod = (final_abilities["Con"] - 10) // 2
        wis_mod = (final_abilities["Wis"] - 10) // 2
        cha_mod = (final_abilities["Cha"] - 10) // 2

        # Ordre des classes tel qu'apparu dans la progression
        class_order: list[int] = []
        class_counts: dict[int, int] = {}
        total_hp = 0
        total_fp = 0
        all_feats: list[int] = []
        all_spells: list[int] = []

        for fid in self.preserved_extra_feats:
            if fid not in all_feats:
                all_feats.append(fid)
        for sid in self.preserved_extra_spells:
            if sid not in all_spells:
                all_spells.append(sid)

        for i, lb in enumerate(self.levels):
            if lb.class_id not in class_counts:
                class_order.append(lb.class_id)
            class_counts[lb.class_id] = class_counts.get(lb.class_id, 0) + 1
            cdef = ruleset.get_class(lb.class_id)
            total_hp += max(1, cdef.hit_die + con_mod)
            if cdef.force_die > 0:
                total_fp += cdef.force_die + max(0, wis_mod + cha_mod) if i == 0 else cdef.force_die

            for fid in self.auto_granted_feats_at(i, ruleset):
                if fid not in all_feats:
                    all_feats.append(fid)
            for fid in lb.chosen_feats:
                if fid not in all_feats:
                    all_feats.append(fid)
            for sid in lb.chosen_spells:
                if sid not in all_spells:
                    all_spells.append(sid)

        fort, ref, will = ruleset.compute_base_saves(class_counts)
        final_skills = self.cumulative_skills_up_to(final_idx)
        leftover_sp = max(0, self.skill_budget_at(final_idx, ruleset))

        return {
            "abilities": final_abilities,
            "classes": [(cid, class_counts[cid]) for cid in class_order],
            "feats": all_feats,
            "spells": all_spells,
            "skills": final_skills,
            "skill_points": leftover_sp,
            "hit_points": max(1, total_hp),
            "force_points": max(0, total_fp),
            "fort_save": fort,
            "ref_save": ref,
            "will_save": will,
        }


def reconstruct_character_build(
    char: CharacterRecord,
    ruleset: Ruleset,
) -> CharacterBuild:
    """Reconstruit un `CharacterBuild` niveau par niveau.

    - Utilise `char.level_history` (`LvlStatList`) en priorité quand il est complet,
      ce qui conserve exactement le niveau de prise de la classe de prestige, les
      augmentations de caractéristiques, les dons, les pouvoirs et les compétences.
    - Utilise une reconstruction déterministe légale en repli quand `LvlStatList` est
      absent ou incomplet (cas standard des compagnons `availnpc*.utc`).
    """
    if char.level_history and len(char.level_history) == char.total_level:
        return _reconstruct_from_history(char, ruleset)
    return _reconstruct_deterministic(char, ruleset)


def _reconstruct_from_history(char: CharacterRecord, ruleset: Ruleset) -> CharacterBuild:
    # Déduire les caractéristiques de base au niveau 1 en retirant les LvlStatAbility
    base_abil = dict(char.abilities)
    for entry in char.level_history:
        if entry.ability_increase is not None and 0 <= entry.ability_increase < len(ABILITY_NAMES):
            key = ABILITY_NAMES[entry.ability_increase]
            base_abil[key] = max(3, base_abil.get(key, 10) - 1)

    budget = (
        PC_ABILITY_POINT_BUY_BUDGET
        if char.is_pc
        else total_ability_point_buy(base_abil)
    )
    build = CharacterBuild(
        slot_id=char.slot_id,
        is_pc=char.is_pc,
        npc_index=char.npc_index,
        name=char.name,
        original_name=char.name,
        source_location=char.source_location,
        experience=char.experience,
        base_abilities=base_abil,
        ability_budget=budget,
    )

    seen_in_history_feats: set[int] = set()
    seen_in_history_spells: set[int] = set()

    for idx, entry in enumerate(char.level_history):
        ranks = list(entry.skill_ranks[:NUM_SKILLS])
        while len(ranks) < NUM_SKILLS:
            ranks.append(0)

        lb = LevelBuild(
            level=idx + 1,
            class_id=entry.class_id,
            ability_inc=entry.ability_increase,
            skill_ranks=ranks,
        )
        build.levels.append(lb)

        auto_feats = set(build.auto_granted_feats_at(idx, ruleset))
        quota_f = build.feat_quota(idx, ruleset)
        for fid in entry.feats:
            seen_in_history_feats.add(fid)
            if fid in auto_feats:
                continue
            fdef = ruleset.feats.get(fid)
            cdef = ruleset.get_class(lb.class_id)
            if fdef is not None and fdef.class_list.get(cdef.code, 4) in (0, 1):
                if len(lb.chosen_feats) < quota_f and fid not in lb.chosen_feats:
                    lb.chosen_feats.append(fid)
                elif fid not in build.preserved_extra_feats:
                    build.preserved_extra_feats.append(fid)
            else:
                if fid not in build.preserved_extra_feats:
                    build.preserved_extra_feats.append(fid)

        quota_p = build.power_quota(idx, ruleset)
        for sid in entry.spells:
            seen_in_history_spells.add(sid)
            sdef = ruleset.spells.get(sid)
            if sdef is not None and sdef.is_force_power and len(lb.chosen_spells) < quota_p:
                if sid not in lb.chosen_spells:
                    lb.chosen_spells.append(sid)
            elif sid not in build.preserved_extra_spells:
                build.preserved_extra_spells.append(sid)

    # Préserver tout don/pouvoir présent sur le personnage mais absent de LvlStatList (dons de quête/script)
    all_auto_and_chosen: set[int] = set(build.preserved_extra_feats)
    for i, lb in enumerate(build.levels):
        all_auto_and_chosen.update(build.auto_granted_feats_at(i, ruleset))
        all_auto_and_chosen.update(lb.chosen_feats)
    for fid in char.feats:
        if fid not in all_auto_and_chosen:
            build.preserved_extra_feats.append(fid)

    all_spells_accounted: set[int] = set(build.preserved_extra_spells)
    for lb in build.levels:
        all_spells_accounted.update(lb.chosen_spells)
    # Si des pouvoirs de la Force connus dans ClassList n'étaient pas dans LvlStatList, les placer légalement
    missing_force_spells: list[int] = []
    for sid in char.spells:
        if sid in all_spells_accounted:
            continue
        sdef = ruleset.spells.get(sid)
        if sdef is not None and sdef.is_force_power:
            missing_force_spells.append(sid)
        else:
            build.preserved_extra_spells.append(sid)

    if missing_force_spells:
        _assign_spells_deterministically(build, missing_force_spells, ruleset)

    return build


def _reconstruct_deterministic(char: CharacterRecord, ruleset: Ruleset) -> CharacterBuild:
    """Repli déterministe quand `LvlStatList` est vide (compagnons)."""
    # Construire la séquence des classes (dans l'ordre de ClassList)
    class_seq: list[int] = []
    for cid, clvl in char.classes:
        class_seq.extend([cid] * max(0, clvl))
    if not class_seq:
        class_seq = [3]

    total_lvl = len(class_seq)
    num_abil_incs = total_lvl // 4
    base_abil = dict(char.abilities)
    # Estimer les augmentations aux niveaux 4/8/12 sur la caractéristique la plus haute
    inferred_incs: list[int] = []
    for _ in range(num_abil_incs):
        best_idx = max(range(len(ABILITY_NAMES)), key=lambda idx: base_abil[ABILITY_NAMES[idx]])
        if base_abil[ABILITY_NAMES[best_idx]] > 8:
            base_abil[ABILITY_NAMES[best_idx]] -= 1
            inferred_incs.append(best_idx)
        else:
            inferred_incs.append(0)

    budget = (
        PC_ABILITY_POINT_BUY_BUDGET
        if char.is_pc
        else total_ability_point_buy(base_abil)
    )
    build = CharacterBuild(
        slot_id=char.slot_id,
        is_pc=char.is_pc,
        npc_index=char.npc_index,
        name=char.name,
        original_name=char.name,
        source_location=char.source_location,
        experience=char.experience,
        base_abilities=base_abil,
        ability_budget=budget,
    )

    inc_iter = iter(inferred_incs)
    for i, cid in enumerate(class_seq):
        lvl = i + 1
        lb = LevelBuild(
            level=lvl,
            class_id=cid,
            ability_inc=(next(inc_iter, 0) if lvl % 4 == 0 else None),
        )
        build.levels.append(lb)

    # Répartir les compétences totales (on place le total au niveau 1 puis on étale légalement)
    remaining_skills = list(char.skills[:NUM_SKILLS])
    while len(remaining_skills) < NUM_SKILLS:
        remaining_skills.append(0)
    for i, lb in enumerate(build.levels):
        for s_idx in range(NUM_SKILLS):
            if remaining_skills[s_idx] <= 0:
                continue
            cap = lb.level + 3 if ruleset.is_class_skill(lb.class_id, s_idx) else (lb.level + 3) // 2
            cur_total = sum(x.skill_ranks[s_idx] for x in build.levels[:i])
            can_add = max(0, min(remaining_skills[s_idx], cap - cur_total))
            if can_add > 0:
                lb.skill_ranks[s_idx] = can_add
                remaining_skills[s_idx] -= can_add
    # Si un reliquat dépasse le plafond théorique, on l'attache au dernier niveau pour ne rien perdre
    if any(r > 0 for r in remaining_skills) and build.levels:
        for s_idx, r in enumerate(remaining_skills):
            build.levels[-1].skill_ranks[s_idx] += r

    # Dons : exclure les dons auto-accordés puis placer les dons sélectionnables niveau par niveau
    all_auto: set[int] = set()
    for i in range(len(build.levels)):
        all_auto.update(build.auto_granted_feats_at(i, ruleset))

    remaining_feats = [fid for fid in char.feats if fid not in all_auto]
    for i, lb in enumerate(build.levels):
        quota = build.feat_quota(i, ruleset)
        if quota <= 0:
            continue
        owned = build.owned_feats_before(i, ruleset)
        bab = ruleset.compute_bab(build.class_levels_up_to(i))
        abil = build.abilities_at(i)
        placed_here: list[int] = []
        for fid in list(remaining_feats):
            if len(lb.chosen_feats) >= quota:
                break
            ok, _ = ruleset.is_feat_selectable(
                fid,
                class_id=lb.class_id,
                char_level=lb.level,
                bab=bab,
                abilities=abil,
                owned_feats=owned | set(lb.chosen_feats),
            )
            if ok:
                lb.chosen_feats.append(fid)
                placed_here.append(fid)
        for fid in placed_here:
            remaining_feats.remove(fid)

    # Tout don restant (don de compagnon unique ou spécial) est préservé automatiquement
    build.preserved_extra_feats.extend(remaining_feats)

    # Pouvoirs de la Force
    force_spells: list[int] = []
    for sid in char.spells:
        sdef = ruleset.spells.get(sid)
        if sdef is not None and sdef.is_force_power:
            force_spells.append(sid)
        else:
            build.preserved_extra_spells.append(sid)
    _assign_spells_deterministically(build, force_spells, ruleset)

    return build


def _assign_spells_deterministically(
    build: CharacterBuild, spell_ids: list[int], ruleset: Ruleset
) -> None:
    remaining = list(spell_ids)
    for i, lb in enumerate(build.levels):
        quota = build.power_quota(i, ruleset)
        if quota <= 0:
            continue
        owned = build.owned_spells_before(i)
        placed: list[int] = []
        for sid in list(remaining):
            if len(lb.chosen_spells) >= quota:
                break
            ok, _ = ruleset.is_spell_selectable(
                sid,
                class_id=lb.class_id,
                char_level=lb.level,
                owned_spells=owned | set(lb.chosen_spells),
            )
            if ok:
                lb.chosen_spells.append(sid)
                placed.append(sid)
        for sid in placed:
            remaining.remove(sid)
    build.preserved_extra_spells.extend(remaining)
