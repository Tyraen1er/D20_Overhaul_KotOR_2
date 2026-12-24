"""Session d'édition et écriture des seules ressources modifiées."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile

from pykotor.common.language import Gender, Language, LocalizedString
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import GFF, GFFContent, GFFFieldType as Field, GFFList, GFFStruct, bytes_gff, read_gff
from pykotor.resource.type import ResourceType as R

from ..saves.reader import read_save_summary
from ..saves.writer import BACKUP_ROOT_NAME, _apply_build_to_creature_struct, create_backup
from .archive import ResourceKey, replace_resources


_INTEGER_FIELDS = {
    Field.UInt8: (0, 255), Field.Int8: (-128, 127),
    Field.UInt16: (0, 65535), Field.Int16: (-32768, 32767),
    Field.UInt32: (0, 2**32 - 1), Field.Int32: (-2**31, 2**31 - 1),
}
_FILES = ("SAVEGAME.sav", "savenfo.res", "PARTYTABLE.res", "GLOBALVARS.res")
_INVENTORY = ("inventory", R.RES)
_PC = ("pc", R.UTC)


def set_value(root: GFFStruct, label: str, value, default: Field | None = None) -> None:
    kind = root.what_type(label) if root.exists(label) else default
    if kind is None:
        raise ValueError(label)
    bounds = _INTEGER_FIELDS.get(kind)
    if bounds and (type(value) is not int or not bounds[0] <= value <= bounds[1]):
        raise ValueError(f"{label} · {bounds[0]}–{bounds[1]}")
    getattr(root, f"set_{'locstring' if kind == Field.LocalizedString else kind.name.lower()}")(label, value)


def list_field(root: GFFStruct, label: str) -> GFFList:
    return root.get_list(label) if root.exists(label) else GFFList()


@dataclass
class Character:
    slot: str
    name: str
    root: GFFStruct
    key: ResourceKey
    nested: ResourceKey | None = None


class EditorSave:
    def __init__(self, path: Path, tlk=None):
        self.path = path.resolve()
        self.originals = {name: (self.path / name).read_bytes() for name in _FILES if (self.path / name).is_file()}
        self.summary = read_save_summary(self.path, tlk)
        self.archive = read_erf(self.originals["SAVEGAME.sav"])
        self.files = {name: read_gff(data) for name, data in self.originals.items() if name.endswith(".res")}
        self.docs: dict[ResourceKey, GFF] = {}
        self.modules: dict[ResourceKey, tuple[ResourceKey, GFF]] = {}
        self.pending_files: set[str] = set()
        self.pending_resources: set[ResourceKey] = set()
        self.characters: dict[str, Character] = {}

        for record in self.summary.characters:
            key = (record.slot_id, R.UTC)
            if record.is_pc and ".sav/" in record.source_location:
                key = (record.source_location.split(".sav/", 1)[0].lower(), R.SAV)
                module = read_erf(self.archive.get(*key))
                ifo = next(resource for resource in module if resource.restype == R.IFO)
                nested = (str(ifo.resref).lower(), R.IFO)
                doc = read_gff(ifo.data)
                self.modules[key] = (nested, doc)
                root = doc.root.get_list("Mod_PlayerList")[0]
                self.characters[record.slot_id] = Character(record.slot_id, record.name, root, key, nested)
            else:
                root = self.document(key).root
                self.characters[record.slot_id] = Character(record.slot_id, record.name, root, key)

    def document(self, key: ResourceKey) -> GFF:
        if key not in self.docs:
            data = self.archive.get(*key)
            if data is None and key != _INVENTORY:
                raise ValueError(key[0])
            self.docs[key] = read_gff(data) if data is not None else GFF(GFFContent.INV)
        return self.docs[key]

    @property
    def inventory(self) -> GFFStruct:
        return self.document(_INVENTORY).root

    @property
    def dirty(self) -> bool:
        return bool(self.pending_files or self.pending_resources)

    def character_changed(self, character: Character, *labels: str) -> None:
        self.pending_resources.add(character.key)
        if character.nested and self.archive.get(*_PC) is not None:
            target = self.document(_PC).root
            for label in labels:
                if character.root.exists(label):
                    set_value(target, label, deepcopy(character.root.acquire(label, None)), character.root.what_type(label))
                elif target.exists(label):
                    target.remove(label)
            self.pending_resources.add(_PC)

    def rename(self, character: Character, name: str) -> None:
        if not name.strip():
            raise ValueError("Name")
        text = LocalizedString.from_invalid()
        for lang in (Language.FRENCH, Language.ENGLISH):
            for gender in (Gender.MALE, Gender.FEMALE):
                text.set_data(lang, gender, name)
        for field in ("FirstName", "Mod_FirstName"):
            if field == "FirstName" or character.root.exists(field):
                character.root.set_locstring(field, text)
        for field in ("LastName", "Mod_LastName"):
            if character.root.exists(field):
                character.root.set_locstring(field, LocalizedString.from_invalid())
        character.name = name
        if character.slot == "pc":
            self.update_file("savenfo.res", "PCNAME", name)
            if "PARTYTABLE.res" in self.files:
                self.update_file("PARTYTABLE.res", "PT_PCNAME", name)
        self.character_changed(character, "FirstName", "LastName", "Mod_FirstName", "Mod_LastName")

    def respec(self, character: Character, build, rules) -> None:
        before = (build.original_name, character.name)
        _apply_build_to_creature_struct(character.root, build, rules)
        labels = ("Str", "Dex", "Con", "Int", "Wis", "Cha", "HitPoints", "CurrentHitPoints", "MaxHitPoints",
                  "ForcePoints", "CurrentForce", "MaxForcePoints", "FortSaveThrow", "RefSaveThrow", "WillSaveThrow",
                  "SkillPoints", "SkillList", "FeatList", "ClassList", "LvlStatList")
        self.character_changed(character, *labels)
        if build.name.strip() and build.name.strip() not in before:
            self.rename(character, build.name.strip())

    def update_file(self, file: str, label: str, value) -> None:
        set_value(self.files[file].root, label, value)
        self.pending_files.add(file)

    def set_inventory(self, items: GFFList) -> None:
        self.inventory.set_list("ItemList", items)
        self.pending_resources.add(_INVENTORY)

    def _prepared(self) -> dict[str, bytes]:
        files = {name: bytes_gff(self.files[name]) for name in sorted(self.pending_files)}
        changes = {}
        for key in self.pending_resources:
            if key in self.modules:
                nested, doc = self.modules[key]
                changes[key] = replace_resources(self.archive.get(*key), {nested: bytes_gff(doc)})
            else:
                changes[key] = bytes_gff(self.docs[key])
        if _INVENTORY in changes and self.archive.get(*_INVENTORY) is None:
            # Un slot dépourvu de ressource doit recevoir une nouvelle clé ERF.
            from pykotor.resource.formats.erf import bytes_erf

            archive = read_erf(self.originals["SAVEGAME.sav"])
            for key, data in changes.items():
                archive.set_data(*key, data)
            files["SAVEGAME.sav"] = bytes_erf(archive)
        elif changes:
            files["SAVEGAME.sav"] = replace_resources(self.originals["SAVEGAME.sav"], changes)
        return {name: data for name, data in files.items() if data != self.originals[name]}

    def commit(self) -> Path | None:
        files = self._prepared()
        if not files:
            self.pending_files.clear()
            self.pending_resources.clear()
            return None
        backup = write_transaction(self.path, self.originals, files)
        self.originals.update(files)
        if "SAVEGAME.sav" in files:
            self.archive = read_erf(files["SAVEGAME.sav"])
        self.pending_files.clear()
        self.pending_resources.clear()
        return backup


def _stage(path: Path, data: bytes) -> Path:
    with NamedTemporaryFile(dir=path, prefix=".d20-editor-", suffix=".tmp", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(data)
        except BaseException:
            handle.close()
            temporary.unlink(missing_ok=True)
            raise
    return temporary


def write_transaction(path: Path, originals: dict[str, bytes], files: dict[str, bytes]) -> Path:
    backup_root = path.parent / BACKUP_ROOT_NAME
    backup_root.mkdir(exist_ok=True)
    lock = backup_root / f".{path.name}.editor-lock"
    lock.touch(exist_ok=False)
    staged: dict[str, Path] = {}
    applied: list[str] = []
    try:
        if any((path / name).read_bytes() != data for name, data in originals.items()):
            raise RuntimeError("Save changed on disk / La sauvegarde a changé sur le disque.")
        backup = create_backup(path, backup_root)
        if any((backup / name).read_bytes() != data for name, data in originals.items()):
            raise RuntimeError(f"Save changed during backup / Sauvegarde modifiée pendant la copie · {backup}")
        for name, data in files.items():
            staged[name] = _stage(path, data)
        try:
            for name, file in staged.items():
                target = path / name
                if target.read_bytes() != originals[name]:
                    raise RuntimeError(f"Concurrent write / Écriture concurrente · {name}")
                file.replace(target)
                applied.append(name)
        except BaseException:
            for name in reversed(applied):
                target = path / name
                if target.read_bytes() != files[name]:
                    raise RuntimeError(f"Recovery needed / Restauration nécessaire · {backup}")
                recovery = _stage(path, originals[name])
                try:
                    recovery.replace(target)
                except OSError as exc:
                    raise RuntimeError(f"Recovery needed / Restauration nécessaire · {backup}") from exc
                finally:
                    recovery.unlink(missing_ok=True)
            raise
        return backup
    finally:
        for file in staged.values():
            file.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)
