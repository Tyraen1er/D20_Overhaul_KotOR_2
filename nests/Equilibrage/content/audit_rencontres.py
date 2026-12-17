"""Relie les créatures et les déclencheurs de KotOR II à leurs ressources de combat."""

from __future__ import annotations

import argparse
import csv
import math
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from pykotor.common.misc import ResRef
from pykotor.common.scriptdefs import TSL_FUNCTIONS
from pykotor.extract.installation import Installation, SearchLocation
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import GFFFieldType, read_gff
from pykotor.resource.formats.gff.io_gff import GFFBinaryReader
from pykotor.resource.formats.ncs import NCSInstructionType as Op, read_ncs
from pykotor.resource.formats.rim import read_rim
from pykotor.resource.formats.twoda import read_2da
from pykotor.resource.type import ResourceType as R

from audit_bestiaire import LEVELS, coefficients_from_game, creature_fields, projected_hp, vitality_parts


HEAL_SPELLS = {10, 11, 15, 28, 134, 282}
HEAL_ITEMS = {64, 65, 66, 84, 127, 128}
REGEN_ITEM = 35
HOSTILE_FACTIONS = {1, 3}
PLAYER_AND_FRIENDLY_FACTIONS = {0, 2, 4}
CC_POWERS = (
    'STUN', 'STASIS', 'FEAR', 'HORROR', 'INSANITY', 'SLOW', 'AFFLICTION', 'PLAGUE',
    'PUSH', 'WHIRLWIND', 'WAVE', 'GRIP', 'CHOKE', 'KILL', 'CRUSH', 'DESTROY_DROID',
    'DISABLE_DROID', 'PARALY', 'SLEEP', 'HOLD', 'DOMINATE',
)
TRACKED_ACTIONS = {
    'apparition': {'CreateObject', 'CopyObject', 'SetEncounterActive', 'SetEncounterSpawnsMax',
                   'SetEncounterSpawnsCurrent', 'DestroyObject', 'SpawnAvailableNPC'},
    'hostilite': {'ChangeToStandardFaction', 'ChangeFaction', 'SetIsTemporaryEnemy',
                  'SetIsTemporaryFriend', 'SetIsTemporaryNeutral', 'ActionAttack', 'SetNPCAIStyle'},
    'seuil_ou_soin': {'EffectHeal', 'EffectRegenerate', 'EffectVPRegenModifier', 'SetMinOneHP',
                     'SetPlotFlag', 'GetCurrentHitPoints', 'GetMaxHitPoints', 'GetIsDead',
                     'SetMaxHitPoints', 'SetCurrentHitPoints', 'EffectResurrection', 'EffectDeath',
                     'RemoveEffect', 'ClearAllEffects', 'SetAbilityScore', 'ModifyAbilityScore',
                     'EffectFPRegenModifier', 'SetNPCForcePoints'},
    'cc': {'EffectStunned', 'EffectKnockdown', 'EffectParalyze', 'EffectDazed',
           'EffectSleep', 'EffectFrightened', 'EffectConfused', 'EffectMovementSpeedDecrease',
           'EffectMovementSpeedIncrease', 'EffectCutsceneImmobilize', 'EffectCutsceneParalyze',
           'EffectForcePushed', 'EffectSpellFailure', 'EffectAbilityDecrease', 'EffectPoison'},
    'sauvegarde': {'FortitudeSave', 'ReflexSave', 'WillSave', 'SavingThrow',
                   'GetSpellResistance', 'GetSpellSaveDC', 'ResistForcePower'},
    'groupe': {'AddPartyMember', 'RemovePartyMember', 'SetPartyLeader', 'SetPartyMember',
               'SetNPCSelectability', 'SetPartyRestrictMode', 'ShowPartySelectionGUI',
               'AddAvailableNPCByObject', 'AddAvailableNPCByTemplate', 'RemoveAvailableNPC',
               'SwitchPlayerCharacter', 'SetSoloMode'},
    'terrain': {'SetLocked', 'ActionCloseDoor', 'ActionOpenDoor', 'JumpToLocation',
                'ActionJumpToLocation', 'SetAreaUnescapable', 'SetAreaTransitionBMP'},
    'scene': {'ActionStartConversation', 'SetCommandable', 'SetPlayerRestrictMode',
              'SetGlobalFadeOut', 'StartNewModule', 'SetScript', 'ExecuteScript'},
    'offense': {'EffectDamage', 'EffectDamageForcePoints', 'ActionCastSpellAtObject',
                'ActionCastSpellAtLocation', 'ActionUseTalentOnObject', 'ActionUseTalentAtLocation',
                'ActionUseItemOnObject', 'EffectDamageIncrease', 'EffectBlasterDeflectionIncrease'},
    'protection': {'EffectDamageImmunityIncrease', 'EffectDamageReduction', 'EffectDamageResistance',
                   'EffectImmunity', 'EffectForceShield', 'EffectForceResistanceIncrease',
                   'EffectSavingThrowDecrease', 'EffectSavingThrowIncrease', 'EffectACIncrease',
                   'ModifyReflexSavingThrowBase', 'ModifyFortitudeSavingThrowBase', 'ModifyWillSavingThrowBase'},
}
ACTION_KIND = {name: kind for kind, names in TRACKED_ACTIONS.items() for name in names}
STOCK_HOOKS = ('k_def_', 'k_hen_', 'k_ai_master')

# Le groupe décrit le personnage contrôlé et ses alliés disponibles, pas le nombre
# de créatures du GIT. Les modules à scènes successives restent à contexte variable.
PARTY = {
    '001ebo': 'T3 seul dans le tutoriel',
    '003ebo': 'variable selon le dialogue (Visas, entraînements, abordages)',
    '101per': 'Exilé seul sur la première visite, puis groupe selon le segment',
    '102per': 'T3 seul puis autre segment avec l’Exilé',
    '103per': 'variable (T3 puis Exilé selon le segment)',
    '104per': 'Exilé seul sur le trajet initial',
    '105per': 'variable selon le segment',
    '106per': 'groupe à la fuite de Péragus, puis séquence de tourelle',
    '107per': 'segment de tourelle, règles de mini-jeu',
    '151har': 'groupe de fuite de Péragus',
    '152har': 'groupe de fuite de Péragus',
    '153har': 'groupe de fuite, séparation de Kreia en cours de séquence',
    '262tel': 'variable (duels de l’Exilé ou de la Servante, selon la scène)',
    '304nar': 'variable (Exilé, Mira, gaz par zone)',
    '305nar': 'Mira ou Hanharr seul en fosse, puis Exilé selon le segment',
    '306nar': 'Atton seul face aux Sœurs jumelles, autres segments en groupe',
    '351nar': 'deux compagnons au départ, Exilé rejoignable sur le yacht',
    '303nar': 'variable (phase aux docks et passages de T3-M4 en solo)',
    '410dxn': 'détachement de trois compagnons, sans Exilé',
    '411dxn': 'détachement de trois compagnons, sans Exilé',
    '506ond': 'groupe durant le palais, Exilé seul dans le duel de Kavar',
    '602dan': 'variable (défense de Khoonda, duel de Vrook)',
    '711kor': 'Exilé seul dans les visions',
    '852nih': 'Exilé, Visas et Mandalore, branche de perte de Visas possible',
    '901mal': 'principalement Exilé seul, séquences des compagnons à part',
    '902mal': 'Exilé seul et séquences de compagnons selon le segment',
    '903mal': 'Exilé seul sur sa route, séquences des compagnons TSLRCM',
    '904mal': 'Exilé seul',
    '905mal': 'Exilé seul sur sa route, séquences des compagnons TSLRCM',
    '906mal': 'Exilé seul sur sa route, séquences des compagnons TSLRCM',
    '907mal': 'variable selon la scène TSLRCM',
    '909mal': 'Atton seul face à Sion si le duel TSLRCM est déclenché',
    '298tel': 'HK-47 seul sur la mission de l’usine',
    '299tel': 'HK-47 seul sur la mission de l’usine',
}

VERIFIED_HOSTILES = {
    '003ebo': ('visasbed',),
    '101per': ('p_hk048',),
    '232tel': ('c_drdmkfour001',),
    '261tel': ('n_hk50_002', 'n_hk50_003', 'n_hk50_004'),
    '262tel': ('n_darthtraya001', 'n_darthtraya002'),
    '302nar': ('g_thug006',),
    '303nar': ('npc_vrook002',),
    '306nar': ('n_twilekf004', 'n_twilekf005'),
    '402dxn': ('c_zakkeg002',),
    '411dxn': ('g_darkjedi004', 'ritual_follower'),
    '504ond': ('g_darkjedi006',),
    '506ond': ('n_calonord001', 'npc_kavar', 'c_drexl002'),
    '602dan': ('npc_azkul', 'npc_vrook'),
    '604dan': ('g_kinrath_mom',),
    '702kor': ('n_darthsion001',),
    '711kor': ('npc_v_malak', 'revan_fake'),
    '852nih': ('n_darthnihilu001', 'zbyls_nih'),
    '902mal': ('c_stormbeast004',),
    '903mal': ('n_darthsion002',),
    '904mal': ('n_darthtraya001', 'c_lightsaber001', 'c_lightsaber002', 'c_lightsaber003'),
    '909mal': ('909sion',),
}


def joined(values, *, unique=True):
    return ' | '.join(map(str, sorted(set(values)) if unique else values))


def hooks(root):
    return {f: str(v).lower() for f, _, v in root if str(v) and
            (f.startswith(('Script', 'On', 'Mod_On')) or f == 'Mod_OnUsrDefined')}


def name_at(table, index, col='label'):
    return table.get_cell(index, col) if 0 <= index < table.get_height() else ''


def describe_ids(table, ids):
    return joined(f'{i} {name_at(table, i)}' for i in ids)


def position(root):
    return tuple(round(root.acquire(f'{axis}Position', root.acquire(axis, 0.0)), 2) for axis in 'XYZ')


def write_csv(path, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        fields = list(dict.fromkeys(key for row in rows for key in row))
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter=';')
        writer.writeheader()
        writer.writerows(rows)


class Game:
    def __init__(self, path):
        self.install = Installation(path)
        self.overrides = {(p.stem.lower(), p.suffix.lower()): p for p in (path / 'Override').rglob('*')
                          if p.is_file()}
        self.files = {p.name.lower(): p for p in (path / 'Modules').iterdir()
                      if p.suffix.lower() in ('.rim', '.mod')}
        self.coefficients = coefficients_from_game(path)
        self.tables = {k: read_2da(self.base(k, R.TwoDA)[0]) for k in
                       ('spells', 'feat', 'classes', 'baseitems', 'itempropdef',
                        'iprp_monstcost', 'iprp_monsterdam', 'iprp_onhit')}
        self.toughness = {i: {'TOUGHNESS': 1, 'MASTER_TOUGHNESS': 2}[label]
                          for i in range(self.tables['feat'].get_height())
                          if (label := name_at(self.tables['feat'], i)) in {'TOUGHNESS', 'MASTER_TOUGHNESS'}}

    @lru_cache(maxsize=None)
    def base(self, ref, kind):
        path = self.overrides.get((ref, f'.{kind.extension}'))
        if path:
            return path.read_bytes(), f'Override/{path.name}'
        found = self.install.resource(ref, kind, order=[SearchLocation.CHITIN])
        return (found.data, found.filepath.name) if found else (None, '')

    def areas(self):
        return sorted({Path(name).stem.removesuffix('_s') for name in self.files})

    def resources(self, area):
        resources = defaultdict(dict)
        for name in (f'{area}.rim', f'{area}_s.rim', f'{area}.mod'):
            path = self.files.get(name)
            if path is None:
                continue
            reader = read_erf if path.suffix.lower() == '.mod' else read_rim
            for entry in reader(path):
                resources[entry.restype][str(entry.resref).lower()] = (entry.data, path.name)
        return resources

    def resource(self, local, ref, kind):
        if (ref, f'.{kind.extension}') in self.overrides or ref not in local.get(kind, {}):
            return self.base(ref, kind)
        return local[kind][ref]


@lru_cache(maxsize=16384)
def gff(data):
    return read_gff(data).root


class DialogReader(GFFBinaryReader):
    """Lit le reste d'un dialogue si un ResRef invalide désigne une ressource inexistante."""

    def __init__(self, data):
        super().__init__(data)
        self.invalid_refs = []

    def _load_field_value_by_id(self, struct, field_type, label, offset):
        try:
            super()._load_field_value_by_id(struct, field_type, label, offset)
        except ResRef.InvalidFormatError as exc:
            if field_type != GFFFieldType.ResRef.value:
                raise
            self.invalid_refs.append((label, str(exc)))
            struct.set_resref(label, ResRef(''))


@lru_cache(maxsize=8192)
def script_info(data):
    """Extrait les appels et seulement les arguments qui sont des constantes à l'appel."""
    try:
        instructions = read_ncs(data).instructions
    except ValueError as exc:
        if data.lstrip().startswith((b'void main', b'#include')):
            return (), 'NSS texte stocké comme NCS, sans bytecode exploitable'
        return (), f'{type(exc).__name__}: {exc}'
    events = []
    for index, inst in enumerate(instructions):
        if inst.ins_type != Op.ACTION or inst.args[0] >= len(TSL_FUNCTIONS):
            continue
        name = TSL_FUNCTIONS[inst.args[0]].name
        if name not in ACTION_KIND:
            continue
        window = instructions[max(0, index - 9):index]
        immediate = ''
        if name == 'ExecuteScript' and window and window[-1].ins_type == Op.CONSTS:
            immediate = str(window[-1].args[0]).lower()
        if name == 'CreateObject' and len(window) >= 2:
            object_type, template = window[-1], window[-2]
            if object_type.ins_type == Op.CONSTI:
                if object_type.args != [1]:
                    immediate = '<non-creature>'
                elif template.ins_type == Op.CONSTS:
                    immediate = str(template.args[0]).lower()
        if name == 'ChangeToStandardFaction' and len(window) >= 4:
            faction, nth, tag, lookup = window[-4:]
            if (faction.ins_type == Op.CONSTI and faction.args[0] in HOSTILE_FACTIONS
                    and nth.ins_type == Op.CONSTI and tag.ins_type == Op.CONSTS
                    and lookup.ins_type == Op.ACTION and TSL_FUNCTIONS[lookup.args[0]].name == 'GetObjectByTag'):
                immediate = str(tag.args[0]).lower()
        strings = tuple(str(i.args[0]).lower() for i in window if i.ins_type == Op.CONSTS)
        events.append((index, name, immediate, strings))
    return tuple(events), ''


def dialog_scripts(root):
    for part in ('StartingList', 'EntryList', 'ReplyList'):
        for i, node in enumerate(root.acquire(part, ())):
            for fld in ('Active', 'Active2', 'Script', 'Script2'):
                if ref := str(node.acquire(fld, '')).lower():
                    yield f'{part}[{i}].{fld}', ref
            for linked in ('EntriesList', 'RepliesList'):
                for j, link in enumerate(node.acquire(linked, ())):
                    for fld in ('Active', 'Active2'):
                        if ref := str(link.acquire(fld, '')).lower():
                            yield f'{part}[{i}].{linked}[{j}].{fld}', ref


def item_profile(game, local, items, equipment):
    baseitems = game.tables['baseitems']
    properties = game.tables['itempropdef']
    heals = Counter()
    regen, shields, weapons, armor, defenses, impacts, missing, usable = [], [], [], [], [], [], [], []
    for ref, slot in [(name, 0) for name in items] + equipment:
        data, _ = game.resource(local, ref, R.UTI)
        if data is None:
            missing.append(ref)
            continue
        root = gff(data)
        base = root.acquire('BaseItem', -1)
        if (dice := name_at(baseitems, base, 'numdice')).isdigit() and int(dice) > 0:
            die = name_at(baseitems, base, 'dietoroll')
            crit = name_at(baseitems, base, 'critthreat')
            mult = name_at(baseitems, base, 'crithitmult')
            carry = 'équipée' if slot else 'en inventaire'
            weapons.append(f'{ref} {dice}d{die}, marge {crit}, ×{mult} ({carry})')
        if slot == 2:
            armor.append(f'{ref} (CA du type {name_at(baseitems, base, "baseac")}, DEX max {name_at(baseitems, base, "dexbonus")})')
        for p in root.acquire('PropertiesList', ()):
            prop = p.acquire('PropertyName', -1)
            subtype = p.acquire('Subtype', -1)
            cost = p.acquire('CostValue', -1)
            upgrade = p.acquire('UpgradeType', -1)
            if prop == 10 and subtype in HEAL_ITEMS:
                heals[f'{ref}/{subtype}'] += 1
            if prop == REGEN_ITEM and slot and upgrade == -1:
                regen.append(f'{ref}: rang {cost}')
            if p.acquire('UpgradeType', -1) != -1:
                continue
            label = name_at(properties, prop)
            if prop == 10:
                spell = name_at(game.tables['spells'], subtype)
                impact = name_at(game.tables['spells'], subtype, 'impactscript')
                usable.append(f'{ref}/{subtype} {spell} {impact}')
                if impact == 'k_sup_bands' or 'ENERGYSHIELD' in ref:
                    shields.append(f'{ref}/{subtype}')
            elif prop == 51 and slot:
                dice = name_at(game.tables['iprp_monstcost'], cost, 'label')
                dtype = name_at(game.tables['iprp_monsterdam'], subtype)
                weapons.append(f'{ref} {dice} {dtype} (arme naturelle)')
            elif slot and any(token in label.lower() for token in ('saving', 'resist', 'immun', 'damage_reduction')):
                defenses.append(f'{ref}/{prop} {label}/{subtype}/{cost}')
            if 'onhit' in label.lower().replace('_', '') or prop == 32:
                effect = name_at(game.tables['iprp_onhit'], subtype) if prop == 32 else ''
                impacts.append(f'{ref}/{prop} {label}/{subtype} {effect}/{cost}')
    return dict(objets_soin=joined(f'{v}× {k}' for k, v in heals.items()), regeneration_equipement=joined(regen),
                objets_bouclier=joined(shields), armes_des_et_critique=joined(weapons), armure=joined(armor),
                proprietes_defensives=joined(defenses), proprietes_impact=joined(impacts),
                activables_inventaire=joined(usable), uti_absents=joined(missing))


def profile(game, local, root):
    fields = creature_fields(root, game.toughness)
    feat_ids = [f.acquire('Feat', -1) for f in root.acquire('FeatList', ())]
    classes = root.acquire('ClassList', ())
    spells = {s.acquire('Spell', -1) for c in classes for l, _, v in c
              if l.startswith('KnownList') for s in v}
    special = {s.acquire('Spell', -1) for s in root.acquire('SpecAbilityList', ())}
    items = [str(x.acquire('InventoryRes', '')).lower() for x in root.acquire('ItemList', ())]
    equipment = [(str(x.acquire('EquippedRes', '')).lower(), x.struct_id) for x in root.acquire('Equip_ItemList', ())]
    spells_table = game.tables['spells']
    known_cc = {i for i in spells | special if any(k in name_at(spells_table, i) for k in CC_POWERS)}
    data = {**fields, 'nom': game.install.string(root.acquire('FirstName', None), ''),
            'classes': joined(f'{name_at(game.tables["classes"], c.acquire("Class", -1))} {c.acquire("ClassLevel", 0)}'
                              for c in classes),
            'race_id': root.acquire('Race', -1), 'cr_utc': root.acquire('ChallengeRating', 0.0),
            'ca_naturelle': root.acquire('NaturalAC', 0), 'pf_utc': root.acquire('ForcePoints', 0),
            **{key: root.acquire(key, 0) for key in ('Str', 'Dex', 'Int', 'Wis', 'Cha', 'fortbonus', 'refbonus', 'willbonus')},
            'invincible_plot': root.acquire('Plot', 0), 'plancher_1pv': root.acquire('Min1HP', 0),
            'dons': describe_ids(game.tables['feat'], feat_ids), 'pouvoirs': describe_ids(spells_table, spells),
            'capacites_speciales': describe_ids(spells_table, special),
            'soins_force': describe_ids(spells_table, HEAL_SPELLS & (spells | special)),
            'cc_potentiels': describe_ids(spells_table, known_cc),
            'resrefs_equipement': joined(f'{slot}: {ref}' for ref, slot in equipment),
            'resrefs_inventaire': joined(f'{n}× {ref}' for ref, n in Counter(items).items()),
            **item_profile(game, local, items, equipment), 'dialogue': str(root.acquire('Conversation', '')),
            'scripts_utc': joined(f'{k}={v}' for k, v in hooks(root).items())}
    if fields['set_id'] in {0, *game.coefficients}:
        data.update({f'pv_n{n}': projected_hp(fields, n, game.coefficients) for n in LEVELS})
    if scaling := game.coefficients.get(fields['set_id']):
        for n in LEVELS:
            data[f'niv_creature_projete_n{n}'] = fields['class_level_utc'] + vitality_parts(n, fields['set_id'], scaling)[1]
            data[f'multiplicateur_des_arme_n{n}'] = max(1, math.ceil((n - 1) * scaling.damagemult))
    return data


def analyze_area(game, area):
    local = game.resources(area)
    if not local[R.GIT]:
        return [], [], [], None
    git_ref, (data, origin) = next(iter(local[R.GIT].items()))
    git = gff(data)
    area_data, _ = game.resource(local, git_ref, R.ARE)
    are = gff(area_data) if area_data else None
    title = game.install.string(are.acquire('Name', None), '') if are is not None else ''
    party = PARTY.get(area, 'groupe selon la route, verrou local à vérifier')
    roots = defaultdict(set)
    references = defaultdict(set)
    faction_changes = defaultdict(set)
    counts = Counter()
    candidates = set(local[R.UTC])
    positions = []
    encounters = []
    hazards = []
    scripts = []

    def add_hooks(obj, root):
        for fld, script in hooks(root).items():
            roots[script].add(f'{obj}/{fld}')

    if are is not None:
        add_hooks(f'ARE {git_ref}', are)
    for ref, (data, _) in local[R.IFO].items():
        add_hooks(f'IFO {ref}', gff(data))
    event_types = {'TriggerList': R.UTT, 'Placeable List': R.UTP, 'Door List': R.UTD, 'Encounter List': R.UTE}
    for fld, kind in event_types.items():
        for entry in git.acquire(fld, ()):
            ref = str(entry.acquire('TemplateResRef', '')).lower()
            data, source = game.resource(local, ref, kind)
            if data is None:
                continue
            root = gff(data)
            add_hooks(f'{kind.name} {ref}', root)
            marker = (ref + str(root.acquire('Tag', ''))).lower()
            if root.acquire('TrapFlag', 0) or (kind == R.UTT and any(s in marker for s in ('gas', 'gaz'))):
                hazards.append(dict(module=area, zone=title, type_objet=kind.name, resref=ref,
                                    tag=str(root.acquire('Tag', '')), source=source, type_piege=root.acquire('TrapType', -1),
                                    actif=root.acquire('TrapFlag', 0), detecte=root.acquire('TrapDetectable', -1),
                                    desamorcable=root.acquire('TrapDisarmable', -1), dd_detect=root.acquire('TrapDetectDC', -1),
                                    dd_desamorce=root.acquire('DisarmDC', -1),
                                    scripts=joined(f'{k}={v}' for k, v in hooks(root).items()),
                                    x=position(entry)[0], y=position(entry)[1], z=position(entry)[2]))
            if kind != R.UTE:
                continue
            contained = [str(c.acquire('ResRef', '')).lower() for c in root.acquire('CreatureList', ())]
            candidates.update(contained)
            for creature in contained:
                references[creature].add(f'UTE {ref}')
            encounters.append(dict(module=area, zone=title, declencheur=ref, source=source,
                                   creatures_candidates=joined(contained), faction=root.acquire('Faction', -1),
                                   actif_initial=root.acquire('Active', -1), minimum=root.acquire('RecCreatures', -1),
                                   maximum=root.acquire('MaxCreatures', -1), reinitialise=root.acquire('Reset', -1),
                                   reapparitions=root.acquire('Respawns', -1),
                                   positions_spawn=len(entry.acquire('SpawnPointList', ())),
                                   scripts=joined(f'{k}={v}' for k, v in hooks(root).items()),
                                   x=position(entry)[0], y=position(entry)[1], z=position(entry)[2], groupe_joueur=party))

    for index, entry in enumerate(git.acquire('Creature List', ())):
        ref = str(entry.acquire('TemplateResRef', '')).lower()
        candidates.add(ref)
        counts[ref] += 1
        positions.append((index, ref, position(entry)))

    tag_refs = defaultdict(set)
    dialogue_refs = set(local[R.DLG])
    for ref in sorted(candidates):
        data, _ = game.resource(local, ref, R.UTC)
        if data is None:
            continue
        utc = gff(data)
        if tag := str(utc.acquire('Tag', '')).lower():
            tag_refs[tag].add(ref)
        if counts[ref] or references[ref]:
            add_hooks(f'UTC {ref}', utc)
            if conversation := str(utc.acquire('Conversation', '')).lower():
                dialogue_refs.add(conversation)

    for ref in sorted(dialogue_refs):
        data, source = game.resource(local, ref, R.DLG)
        if data:
            try:
                reader = DialogReader(data)
                for address, script in dialog_scripts(reader.load().root):
                    roots[script].add(f'DLG {ref}/{address}')
                if reader.invalid_refs:
                    scripts.append(dict(module=area, script=f'{ref}.dlg', source=source, mutualise='non',
                                        erreur=joined(f'{fld}: {err}' for fld, err in reader.invalid_refs)))
            except ValueError as exc:
                scripts.append(dict(module=area, script=f'{ref}.dlg', source=source, mutualise='non',
                                    erreur=str(exc.__cause__ or exc)))

    queue = list(sorted(set(local[R.NCS]) | set(roots)))
    visited = set()
    while queue:
        ref = queue.pop()
        if ref in visited:
            continue
        visited.add(ref)
        data, source = game.resource(local, ref, R.NCS)
        events, err = script_info(data) if data else ((), 'NCS absent')
        calls = defaultdict(list)
        targets = defaultdict(list)
        tactical = not ref.startswith(STOCK_HOOKS)
        for index, function, argument, literals in events:
            calls[function].append(index)
            if function == 'ExecuteScript' and argument:
                roots[argument].add(f'NCS {ref}@{index}')
                queue.append(argument)
            if function == 'CreateObject' and argument not in ('', '<non-creature>') and game.resource(local, argument, R.UTC)[0]:
                targets['creation_utc_litterale'].append(f'{argument}@{index}')
                references[argument].add(f'NCS {ref}@{index} CreateObject')
                candidates.add(argument)
            elif function == 'CreateObject' and not argument and tactical:
                targets['creation_a_resoudre'].append(str(index))
            if function in TRACKED_ACTIONS['hostilite'] and tactical:
                if function == 'ChangeToStandardFaction' and argument:
                    targets['passage_hostile_litteral'].append(f'{argument}@{index}')
                    for target in tag_refs.get(argument, ()):
                        faction_changes[target].add(f'NCS {ref}@{index} tag {argument} → faction hostile')
                plausible = {t for s in literals for t in (tag_refs.get(s, set()) | ({s} if s in candidates else set()))}
                for target in plausible:
                    targets['references_faction_attaque'].append(f'{target}@{index}')
                    references[target].add(f'NCS {ref}@{index} {function} (cible possible)')

        record = dict(module=area, script=ref, source=source, mutualise='oui' if not tactical else 'non', erreur=err)
        for kind, functions in TRACKED_ACTIONS.items():
            record[kind] = joined(f'{fn}@{",".join(map(str, sites))}' for fn, sites in calls.items() if fn in functions)
        record.update({k: joined(v) for k, v in targets.items()})
        scripts.append(record)

    for row in scripts:
        row['appele_par'] = joined(roots[row['script']])

    profiles = []
    profiles_by_ref = {}
    for ref in sorted(candidates):
        data, source = game.resource(local, ref, R.UTC)
        evidence = references[ref]
        basic = dict(module=area, zone=title, resref=ref, source_utc=source, nb_git=counts[ref],
                     apparitions_liees=joined(evidence), faction_hostile_script=joined(faction_changes[ref]),
                     groupe_joueur=party)
        if data is None:
            profiles.append({**basic, 'statut': 'UTC non résolu'})
            continue
        p = profile(game, local, gff(data))
        if ref in VERIFIED_HOSTILES.get(area, ()):
            status = 'hostile de rencontre vérifié'
        elif p['faction_utc'] in HOSTILE_FACTIONS and counts[ref]:
            status = 'hostile placé'
        elif p['faction_utc'] in HOSTILE_FACTIONS and evidence:
            status = 'hostile sur déclenchement repéré'
        elif faction_changes[ref]:
            status = 'passage hostile écrit dans un script'
        elif evidence:
            status = 'participation scriptée possible'
        elif counts[ref]:
            status = 'placé sans hostilité établie'
        else:
            status = 'template local sans activation identifiée'
        row = {**basic, 'statut': status, **p}
        profiles.append(row)
        profiles_by_ref[ref] = row

    placements = []
    hostiles = [(i, ref, xyz) for i, ref, xyz in positions if
                profiles_by_ref.get(ref, {}).get('faction_utc') in HOSTILE_FACTIONS]
    for index, ref, xyz in positions:
        p = profiles_by_ref.get(ref, {})
        adjacent = [(i, target, point) for i, target, point in hostiles
                    if i != index and math.dist(xyz, point) <= 12]
        allies = [f'{target}#{i}' for i, target, point in positions
                  if i != index and profiles_by_ref.get(target, {}).get('faction_utc') in PLAYER_AND_FRIENDLY_FACTIONS
                  and math.dist(xyz, point) <= 12]
        placements.append(dict(module=area, zone=title, placement_git=index, resref=ref,
                               nom=p.get('nom', ''), set_id=p.get('set_id', ''), statut=p.get('statut', ''),
                               faction=p.get('faction_utc', ''), x=xyz[0], y=xyz[1], z=xyz[2],
                               autres_hostiles_12m=len(adjacent), hostiles_12m=joined(f'{r}#{i}' for i, r, _ in adjacent),
                               factions_pc_ou_ami_12m=joined(allies), groupe_joueur=party))

    limits = {f'are_{k}': are.acquire(k, -1) if are is not None else -1
              for k in ('PlayerOnly', 'NoHangBack', 'NoRest', 'Unescapable')}
    return profiles, placements, scripts, (encounters, hazards, dict(module=area, zone=title, git=origin,
        groupe_joueur=party, placements=len(placements), hostiles_factions_1_3=len(hostiles),
        profils=len(profiles), scripts=len(scripts), declencheurs_ute=len(encounters), pieges_reperes=len(hazards), **limits))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jeu', type=Path, help='Dossier KotOR II avec TSLRCM et Override')
    parser.add_argument('sortie', type=Path, help='Dossier des CSV générés')
    parser.add_argument('--module', help='Limiter à un module pour vérifier une rencontre')
    args = parser.parse_args()
    game = Game(args.jeu)
    args.sortie.mkdir(parents=True, exist_ok=True)
    profiles, placements, scripts, encounters, hazards, modules = [], [], [], [], [], []
    for area in game.areas():
        if args.module and area != args.module.lower():
            continue
        a, b, c, other = analyze_area(game, area)
        if other is None:
            continue
        profiles.extend(a)
        placements.extend(b)
        scripts.extend(c)
        encounters.extend(other[0])
        hazards.extend(other[1])
        modules.append(other[2])
    if not modules:
        parser.error('Aucun module avec un GIT lisible.')
    for name, rows in (('profils', profiles), ('placements', placements), ('scripts', scripts),
                       ('declencheurs', encounters), ('pieges', hazards), ('modules', modules)):
        write_csv(args.sortie / f'{name}.csv', rows)
        print(f'{name}: {len(rows)}')


if __name__ == '__main__':
    main()
