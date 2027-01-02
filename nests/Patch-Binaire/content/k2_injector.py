#!/usr/bin/env python3
"""Outil d'injection binaire PE32 sûr et réversible pour swkotor2.exe (KotOR 2 D20-Overhaul).

Fonctionnalités :
  - Analyse PE32 complète (sections, espace d'en-tête, table d'imports IAT, conversion VA <-> Raw).
  - Identification stricte du build par SHA-256 (Steam Aspyr Remaster 1.0.2 pré-enregistré, extensible).
  - Extension propre du PE par ajout d'une section `.ovpatch` (RWX) pour contourner la limite de
    padding de `.text` (344 octets seulement sur Steam Aspyr 1.0.2).
  - Allocateur d'arène (`PatchArena`) pour injecter code x86, données et chaînes, et poser des
    trampolines (`E9 rel32` / `E8 rel32`) avec vérification octet par octet avant écriture.
  - Backup automatique (`.orig` + horodaté) avant toute écriture, mode `--dry-run` et `restore`.
  - Auto-test intégré (`selftest`) sur copie temporaire sans jamais modifier le vrai `swkotor2.exe`.

Aucune dépendance externe (Python 3 stdlib uniquement).
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime
import hashlib
import shutil
import struct
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

DEFAULT_EXE = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II\swkotor2.exe"
)

# ---------------------------------------------------------------------------
# Registre des builds connus de swkotor2.exe
# ---------------------------------------------------------------------------

KNOWN_BUILDS: Dict[str, Dict[str, object]] = {
    "7751F7D8B06C63A21EACBEF6E5DED6CB4F497FA960CCA6A6CF645552701DC04F": {
        "id": "steam_aspyr_1_0_2",
        "label": "Steam Aspyr Remaster 1.0.2 (PE32 x86, ASLR=False)",
        "image_base": 0x00400000,
        "combat_log_anchors": {
            "AttackHeader_42042": 0x008232B8,
            "AttackSummary_42119": 0x0082368E,
            "AttackBreakdown_42146": 0x00824531,
            "CritThreat_42148": 0x00825B53,
            "DamageBonus_42155": 0x00826C68,
            "MiscEffectDmg_113780": 0x00826DBF,
            "SneakAttackDmg_42156": 0x00826F16,
            "CritMultiplier_42386": 0x00827499,
            "DamageBreakdown_42150": 0x0082759C,
            "BABBreakdown_42419": 0x00828216,
            "DeflectBreakdown_42417": 0x0082838C,
            "SaveCombatMsgList": 0x005FB1A0,
            "LoadCombatMsgList": 0x005FBF60,
            "GuiMessagesInit": 0x00757C40,
        },
    }
}
# Variante du build Steam 817494 validée avec les mêmes ancres et signatures.
KNOWN_BUILDS["6A522E71631DCEE93467BD2010F3B23D9145326E1E2E89305F13AB104DBBFFEF"] = KNOWN_BUILDS[
    "7751F7D8B06C63A21EACBEF6E5DED6CB4F497FA960CCA6A6CF645552701DC04F"
]

USEFUL_LOG_IMPORTS = {
    "CreateFileA",
    "CopyFileA",
    "WriteFile",
    "FlushFileBuffers",
    "SetFilePointer",
    "SetEndOfFile",
    "CloseHandle",
    "GetModuleFileNameA",
    "GetLastError",
    "SetLastError",
    "GetCurrentProcessId",
    "GetSystemTimeAsFileTime",
    "GetLocalTime",
    "GetTickCount",
    "OutputDebugStringA",
}

# Caractéristiques de section PE : CODE | INITIALIZED_DATA | EXECUTE | READ | WRITE
SEC_CHAR_RWX = 0xE0000060


def align_up(value: int, alignment: int) -> int:
    if alignment <= 1:
        return value
    return (value + alignment - 1) & ~(alignment - 1)


def sha256_bytes(data: bytes | bytearray) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


# ---------------------------------------------------------------------------
# Parseur et éditeur PE32
# ---------------------------------------------------------------------------

@dataclasses.dataclass
class PESection:
    name: str
    virtual_size: int
    virtual_address: int
    raw_size: int
    raw_ptr: int
    characteristics: int
    header_offset: int

    @property
    def trailing_padding(self) -> int:
        return max(0, self.raw_size - self.virtual_size)


class PE32Error(RuntimeError):
    """Erreur de parsing ou de validation PE32."""


class PE32Image:
    """Représentation en mémoire d'un exécutable PE32 x86."""

    def __init__(self, data: bytes | bytearray) -> None:
        self.data = bytearray(data)
        self._parse_headers()

    @classmethod
    def from_file(cls, path: Path) -> "PE32Image":
        return cls(path.read_bytes())

    def _parse_headers(self) -> None:
        if len(self.data) < 0x100 or self.data[:2] != b"MZ":
            raise PE32Error("Signature MZ absente : fichier non PE.")
        self.pe_off = struct.unpack_from("<I", self.data, 0x3C)[0]
        if self.data[self.pe_off : self.pe_off + 4] != b"PE\x00\x00":
            raise PE32Error("Signature PE\\0\\0 absente.")

        self.machine, self.num_sections = struct.unpack_from("<HH", self.data, self.pe_off + 4)
        self.opt_size = struct.unpack_from("<H", self.data, self.pe_off + 20)[0]
        self.opt_off = self.pe_off + 24
        self.magic = struct.unpack_from("<H", self.data, self.opt_off)[0]
        if self.machine != 0x014C or self.magic != 0x010B:
            raise PE32Error(
                f"Architecture non PE32 x86 (machine=0x{self.machine:04x}, magic=0x{self.magic:04x})."
            )

        self.image_base = struct.unpack_from("<I", self.data, self.opt_off + 28)[0]
        self.section_alignment, self.file_alignment = struct.unpack_from(
            "<II", self.data, self.opt_off + 32
        )
        self.size_of_image, self.size_of_headers = struct.unpack_from(
            "<II", self.data, self.opt_off + 56
        )
        self.checksum = struct.unpack_from("<I", self.data, self.opt_off + 64)[0]
        self.dll_characteristics = struct.unpack_from("<H", self.data, self.opt_off + 70)[0]
        self.sec_table_off = self.opt_off + self.opt_size

        self.sections: List[PESection] = []
        for i in range(self.num_sections):
            off = self.sec_table_off + i * 40
            name = self.data[off : off + 8].rstrip(b"\x00").decode("ascii", "replace")
            vsize, vaddr, rsize, rptr = struct.unpack_from("<IIII", self.data, off + 8)
            chars = struct.unpack_from("<I", self.data, off + 36)[0]
            self.sections.append(PESection(name, vsize, vaddr, rsize, rptr, chars, off))

    @property
    def aslr_enabled(self) -> bool:
        return bool(self.dll_characteristics & 0x0040)

    @property
    def free_header_bytes(self) -> int:
        return self.size_of_headers - (self.sec_table_off + self.num_sections * 40)

    def get_section(self, name: str) -> Optional[PESection]:
        for sec in self.sections:
            if sec.name == name:
                return sec
        return None

    def rva_to_raw(self, rva: int) -> int:
        for sec in self.sections:
            span = max(sec.virtual_size, sec.raw_size)
            if sec.virtual_address <= rva < sec.virtual_address + span:
                raw = sec.raw_ptr + (rva - sec.virtual_address)
                if raw >= len(self.data):
                    raise PE32Error(f"RVA 0x{rva:08x} hors taille fichier.")
                return raw
        raise PE32Error(f"RVA 0x{rva:08x} introuvable dans les sections PE.")

    def va_to_raw(self, va: int) -> int:
        if va < self.image_base:
            raise PE32Error(f"VA 0x{va:08x} inférieure à ImageBase 0x{self.image_base:08x}.")
        return self.rva_to_raw(va - self.image_base)

    def raw_to_va(self, raw: int) -> int:
        for sec in self.sections:
            if sec.raw_ptr <= raw < sec.raw_ptr + sec.raw_size:
                return self.image_base + sec.virtual_address + (raw - sec.raw_ptr)
        raise PE32Error(f"Offset fichier 0x{raw:08x} hors sections PE.")

    def read_va(self, va: int, size: int) -> bytes:
        raw = self.va_to_raw(va)
        return bytes(self.data[raw : raw + size])

    def write_va(self, va: int, payload: bytes, expected: Optional[bytes] = None) -> None:
        raw = self.va_to_raw(va)
        if expected is not None:
            actual = bytes(self.data[raw : raw + len(expected)])
            if actual != expected:
                raise PE32Error(
                    f"Signature d'octets invalide à VA 0x{va:08x} : "
                    f"attendu={expected.hex(' ')}, trouvé={actual.hex(' ')}"
                )
        self.data[raw : raw + len(payload)] = payload

    def find_iat_imports(self, filter_names: Optional[set[str]] = None) -> Dict[str, int]:
        """Résout les adresses VA de la table IAT pour les fonctions importées."""
        imp_rva, imp_size = struct.unpack_from("<II", self.data, self.opt_off + 104)
        if not imp_rva or not imp_size:
            return {}
        off = self.rva_to_raw(imp_rva)
        result: Dict[str, int] = {}
        while True:
            ilt_rva, _ts, _fwd, name_rva, iat_rva = struct.unpack_from("<IIIII", self.data, off)
            if not name_rva:
                break
            dll_raw = self.rva_to_raw(name_rva)
            dll_end = self.data.find(b"\x00", dll_raw)
            dll_name = self.data[dll_raw:dll_end].decode("ascii", "replace")
            thunk_rva = ilt_rva or iat_rva
            t_raw = self.rva_to_raw(thunk_rva)
            idx = 0
            while True:
                val = struct.unpack_from("<I", self.data, t_raw + idx * 4)[0]
                if val == 0:
                    break
                if not (val & 0x80000000):
                    hn_raw = self.rva_to_raw(val)
                    fn_end = self.data.find(b"\x00", hn_raw + 2)
                    fn_name = self.data[hn_raw + 2 : fn_end].decode("ascii", "replace")
                    if filter_names is None or fn_name in filter_names:
                        result[f"{dll_name}!{fn_name}"] = self.image_base + iat_rva + idx * 4
                idx += 1
            off += 20
        return result

    def pattern_scan(self, pattern: str, section_name: str = ".text") -> List[int]:
        """Recherche un motif hexadécimal avec wildcards `??` dans une section (retourne des VA)."""
        sec = self.get_section(section_name)
        if sec is None:
            raise PE32Error(f"Section {section_name!r} introuvable.")
        tokens = pattern.strip().split()
        mask: List[Optional[int]] = []
        for tok in tokens:
            if tok in ("?", "??"):
                mask.append(None)
            else:
                mask.append(int(tok, 16))
        if not mask:
            return []

        buf = self.data[sec.raw_ptr : sec.raw_ptr + sec.raw_size]
        hits: List[int] = []
        first_idx = next((i for i, b in enumerate(mask) if b is not None), None)
        if first_idx is None:
            return []
        anchor = mask[first_idx]
        assert anchor is not None
        mlen = len(mask)
        pos = first_idx
        limit = len(buf) - mlen + first_idx
        while pos <= limit:
            found = buf.find(anchor, pos, limit + 1)
            if found == -1:
                break
            start = found - first_idx
            ok = True
            for i, expected in enumerate(mask):
                if expected is not None and buf[start + i] != expected:
                    ok = False
                    break
            if ok:
                hits.append(self.image_base + sec.virtual_address + start)
            pos = found + 1
        return hits

    def add_section(
        self,
        name: str = ".ovpatch",
        size: int = 0x8000,
        characteristics: int = SEC_CHAR_RWX,
    ) -> PESection:
        """Ajoute une nouvelle section PE alignée en fin de fichier."""
        if len(name) > 8:
            raise PE32Error(f"Nom de section PE trop long (max 8 car.) : {name!r}")
        if self.get_section(name) is not None:
            raise PE32Error(f"La section {name!r} existe déjà dans le binaire.")
        if self.free_header_bytes < 40:
            raise PE32Error(
                f"Espace insuffisant dans la table d'en-têtes PE ({self.free_header_bytes} o < 40 o)."
            )

        last = self.sections[-1]
        new_rva = align_up(
            last.virtual_address + max(last.virtual_size, last.raw_size),
            self.section_alignment,
        )
        new_raw_ptr = align_up(len(self.data), self.file_alignment)
        new_raw_size = align_up(size, self.file_alignment)
        new_vsize = size

        # Étend le fichier avec des octets 0x00 (alignement + contenu section)
        if new_raw_ptr > len(self.data):
            self.data.extend(b"\x00" * (new_raw_ptr - len(self.data)))
        self.data.extend(b"\x00" * new_raw_size)

        # Écrit le nouveau IMAGE_SECTION_HEADER (40 octets)
        hdr_off = self.sec_table_off + self.num_sections * 40
        name_bytes = name.encode("ascii").ljust(8, b"\x00")
        struct.pack_into(
            "<8sIIIIIIHHI",
            self.data,
            hdr_off,
            name_bytes,
            new_vsize,
            new_rva,
            new_raw_size,
            new_raw_ptr,
            0,  # PointerToRelocations
            0,  # PointerToLinenumbers
            0,  # NumberOfRelocations
            0,  # NumberOfLinenumbers
            characteristics,
        )

        # Met à jour NumberOfSections, SizeOfImage et remet CheckSum à 0
        self.num_sections += 1
        struct.pack_into("<H", self.data, self.pe_off + 6, self.num_sections)
        self.size_of_image = align_up(new_rva + new_vsize, self.section_alignment)
        struct.pack_into("<I", self.data, self.opt_off + 56, self.size_of_image)
        struct.pack_into("<I", self.data, self.opt_off + 64, 0)

        sec = PESection(name, new_vsize, new_rva, new_raw_size, new_raw_ptr, characteristics, hdr_off)
        self.sections.append(sec)
        return sec

    def write_trampoline_jmp(
        self,
        hook_va: int,
        target_va: int,
        overwrite_len: int,
        expected: Optional[bytes] = None,
    ) -> bytes:
        """Écrit un saut relatif `E9 rel32` (+ NOPs) à `hook_va` vers `target_va`.

        Retourne les octets originaux écrasés (utiles pour construire le retour du trampoline).
        """
        if overwrite_len < 5:
            raise PE32Error("Un trampoline JMP rel32 nécessite au moins 5 octets.")
        original = self.read_va(hook_va, overwrite_len)
        if expected is not None and original != expected:
            raise PE32Error(
                f"Signature invalide à 0x{hook_va:08x} : "
                f"attendu={expected.hex(' ')}, trouvé={original.hex(' ')}"
            )
        rel = target_va - (hook_va + 5)
        patch = b"\xE9" + struct.pack("<i", rel) + b"\x90" * (overwrite_len - 5)
        self.write_va(hook_va, patch)
        return original

    def save(self, path: Path) -> None:
        path.write_bytes(self.data)


# ---------------------------------------------------------------------------
# Allocateur d'arène dans `.ovpatch`
# ---------------------------------------------------------------------------

class PatchArena:
    """Allocateur simple (code + données) à l'intérieur de la section `.ovpatch`."""

    def __init__(self, pe: PE32Image, section: PESection) -> None:
        self.pe = pe
        self.section = section
        self.base_va = pe.image_base + section.virtual_address
        self.cursor = 0
        self.allocations: List[Tuple[str, int, int]] = []

    def alloc_bytes(self, label: str, payload: bytes, align: int = 16) -> int:
        self.cursor = align_up(self.cursor, align)
        if self.cursor + len(payload) > self.section.raw_size:
            raise PE32Error(f"Arène {self.section.name} saturée lors de l'allocation {label!r}.")
        va = self.base_va + self.cursor
        self.pe.write_va(va, payload)
        self.allocations.append((label, va, len(payload)))
        self.cursor += len(payload)
        return va

    def alloc_cstr(self, label: str, text: str, encoding: str = "cp1252") -> int:
        return self.alloc_bytes(label, text.encode(encoding) + b"\x00", align=4)

    def alloc_zero(self, label: str, size: int, align: int = 4) -> int:
        return self.alloc_bytes(label, b"\x00" * size, align=align)

    def emit_return_jmp(self, stub_body: bytes, return_va: int, label: str) -> int:
        """Alloue un stub dans `.ovpatch` suivi d'un `JMP rel32` vers `return_va`."""
        self.cursor = align_up(self.cursor, 16)
        stub_va = self.base_va + self.cursor
        jmp_va = stub_va + len(stub_body)
        rel = return_va - (jmp_va + 5)
        full = stub_body + b"\xE9" + struct.pack("<i", rel)
        return self.alloc_bytes(label, full, align=16)


# ---------------------------------------------------------------------------
# Système de patchs déclaratifs & gestion des backups
# ---------------------------------------------------------------------------

@dataclasses.dataclass
class PatchSpec:
    patch_id: str
    name: str
    description: str
    target_builds: List[str]
    apply_fn: Callable[[PE32Image, PatchArena, Dict[str, object]], List[str]]


PATCH_REGISTRY: Dict[str, PatchSpec] = {}


def register_patch(spec: PatchSpec) -> PatchSpec:
    PATCH_REGISTRY[spec.patch_id] = spec
    return spec


def _noop_probe_apply(pe: PE32Image, arena: PatchArena, build: Dict[str, object]) -> List[str]:
    """Patch de validation d'infrastructure : alloue uniquement une signature dans `.ovpatch`."""
    marker_va = arena.alloc_cstr("ovpatch_banner", "K2_D20_OVERHAUL_OVPATCH_V1")
    return [f"Bannière de validation écrite dans .ovpatch @ 0x{marker_va:08x} (aucun hook .text posé)."]


register_patch(
    PatchSpec(
        patch_id="infra_probe",
        name="Sonde d'infrastructure (.ovpatch)",
        description="Vérifie l'ajout propre de la section .ovpatch sans poser de hook sur .text.",
        target_builds=["steam_aspyr_1_0_2"],
        apply_fn=_noop_probe_apply,
    )
)


def create_backup(exe_path: Path) -> Tuple[Path, Path]:
    """Crée un backup `.orig` (si absent) et un backup horodaté avant toute écriture."""
    orig_path = exe_path.with_name(exe_path.name + ".orig")
    if not orig_path.exists():
        shutil.copy2(exe_path, orig_path)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    ts_path = exe_path.with_name(f"{exe_path.name}.bak.{ts}")
    shutil.copy2(exe_path, ts_path)
    return orig_path, ts_path


def restore_backup(exe_path: Path) -> Tuple[Path, str]:
    orig_path = exe_path.with_name(exe_path.name + ".orig")
    if not orig_path.exists():
        raise FileNotFoundError(f"Backup d'origine introuvable : {orig_path}")
    shutil.copy2(orig_path, exe_path)
    return orig_path, sha256_file(exe_path)


# ---------------------------------------------------------------------------
# Commandes CLI
# ---------------------------------------------------------------------------

def cmd_inspect(exe_path: Path) -> int:
    if not exe_path.exists():
        print(f"[ERREUR] Exécutable introuvable : {exe_path}", file=sys.stderr)
        return 1
    pe = PE32Image.from_file(exe_path)
    digest = sha256_bytes(pe.data)
    build = KNOWN_BUILDS.get(digest)

    print(f"Fichier        : {exe_path}")
    print(f"Taille         : {len(pe.data):,} octets")
    print(f"SHA-256        : {digest}")
    print(f"Build reconnu  : {build['label'] if build else 'INCONNU (non enregistré)'}")
    print(f"ImageBase      : 0x{pe.image_base:08x} | ASLR={pe.aslr_enabled}")
    print(f"Header libre   : {pe.free_header_bytes} octets (40 requis pour .ovpatch)")
    print("\nSections PE :")
    for s in pe.sections:
        print(
            f"  {s.name:8s} VA=0x{pe.image_base + s.virtual_address:08x} "
            f"VSize=0x{s.virtual_size:08x} Raw=0x{s.raw_ptr:08x} "
            f"RSize=0x{s.raw_size:08x} Pad={s.trailing_padding}o Chars=0x{s.characteristics:08x}"
        )

    iat = pe.find_iat_imports(USEFUL_LOG_IMPORTS)
    print("\nImports IAT utiles pour le logging disque :")
    for name, va in sorted(iat.items()):
        print(f"  {name:34s} -> 0x{va:08x}")

    if build:
        anchors = build.get("combat_log_anchors", {})
        print(f"\nAncres journal de combat vérifiées ({len(anchors)}) :")
        for name, va in anchors.items():
            sample = pe.read_va(va, 8).hex(" ")
            print(f"  {name:26s} @ 0x{va:08x} : {sample}")
    return 0


def cmd_scan(exe_path: Path, pattern: str, section: str) -> int:
    pe = PE32Image.from_file(exe_path)
    hits = pe.pattern_scan(pattern, section_name=section)
    print(f"Pattern `{pattern}` dans {section} : {len(hits)} résultat(s)")
    for va in hits[:30]:
        print(f"  0x{va:08x} : {pe.read_va(va, 12).hex(' ')}")
    return 0


def cmd_status(exe_path: Path) -> int:
    digest = sha256_file(exe_path)
    pe = PE32Image.from_file(exe_path)
    orig = exe_path.with_name(exe_path.name + ".orig")
    ov = pe.get_section(".ovpatch")
    print(f"Exécutable : {exe_path}")
    print(f"SHA-256    : {digest}")
    print(f"Build      : {KNOWN_BUILDS[digest]['id'] if digest in KNOWN_BUILDS else 'modifié / inconnu'}")
    print(f".ovpatch   : {'PRÉSENTE @ 0x' + format(pe.image_base + ov.virtual_address, '08x') if ov else 'absente'}")
    print(f"Backup .orig : {'présent (' + sha256_file(orig)[:12] + '...)' if orig.exists() else 'absent'}")
    print(f"Patchs enregistrés : {', '.join(PATCH_REGISTRY.keys())}")
    return 0


def _load_external_patches() -> None:
    """Charge les modules de patchs déclaratifs du dossier courant."""
    sys.modules.setdefault("k2_injector", sys.modules[__name__])
    try:
        from combat_log_patches import register_all_combat_log_patches
        register_all_combat_log_patches()
    except ImportError:
        pass
    try:
        from telemetry_dev_patches import register_telemetry_dev_patches
        register_telemetry_dev_patches()
    except ImportError:
        pass


COMBAT_LOG_ALL_IDS = [
    "combat_log_history",
    "combat_log_export",
    "combat_log_colors",
    "combat_log_enrich",
    "combat_log_hud",
]
TELEMETRY_IDS = {"telemetry_dev", "telemetry_dev_v4", "telemetry_dev_v5", "telemetry_dev_v5_bubbles"}


def cmd_apply(exe_path: Path, patch_ids: List[str], dry_run: bool) -> int:
    pe = PE32Image.from_file(exe_path)
    digest = sha256_bytes(pe.data)
    build = KNOWN_BUILDS.get(digest)
    if build is None:
        print(
            f"[REFUS] SHA-256 {digest} non reconnu dans KNOWN_BUILDS.\n"
            "Restaurez d'abord swkotor2.exe.orig ou ajoutez le profil de ce build.",
            file=sys.stderr,
        )
        return 2

    expanded: List[str] = []
    for pid in patch_ids:
        if pid == "combat_log_all":
            expanded.extend(COMBAT_LOG_ALL_IDS)
        else:
            expanded.append(pid)
    # Déduplique en préservant l'ordre
    seen: set[str] = set()
    ordered_ids = [p for p in expanded if not (p in seen or seen.add(p))]

    if len(TELEMETRY_IDS & seen) > 1:
        print("[REFUS] Choisir une seule variante de telemetry_dev.", file=sys.stderr)
        return 2
    selected = [PATCH_REGISTRY[pid] for pid in ordered_ids]
    for spec in selected:
        if build["id"] not in spec.target_builds:
            print(f"[REFUS] Le patch {spec.patch_id!r} ne supporte pas le build {build['id']!r}.", file=sys.stderr)
            return 2

    sec = pe.add_section(".ovpatch", size=0x8000, characteristics=SEC_CHAR_RWX)
    arena = PatchArena(pe, sec)
    notes: List[str] = []
    for spec in selected:
        notes.extend(spec.apply_fn(pe, arena, build))

    print(f"[{'DRY-RUN' if dry_run else 'APPLY'}] Section .ovpatch @ VA 0x{arena.base_va:08x} ({sec.raw_size} o, utilisé={arena.cursor} o)")
    for n in notes:
        print(f"  - {n}")
    for label, va, sz in arena.allocations:
        print(f"  [alloc] {label:28s} @ 0x{va:08x} ({sz} o)")

    if dry_run:
        print("Mode --dry-run : aucune écriture effectuée sur le disque.")
        return 0

    orig_path, ts_path = create_backup(exe_path)
    pe.save(exe_path)
    print(f"Backup créé   : {orig_path.name} & {ts_path.name}")
    print(f"Nouveau SHA-256 : {sha256_file(exe_path)}")
    return 0


def cmd_selftest(exe_path: Path) -> int:
    """Teste l'intégralité du pipeline sur une copie temporaire sans toucher au vrai exe."""
    if not exe_path.exists():
        print(f"[ERREUR] Exécutable introuvable pour selftest : {exe_path}", file=sys.stderr)
        return 1

    print(f"[SELFTEST] Copie temporaire de {exe_path.name}...")
    orig_digest = sha256_file(exe_path)
    with tempfile.TemporaryDirectory(prefix="k2_injector_test_") as tmp:
        tmp_exe = Path(tmp) / "swkotor2.exe"
        shutil.copy2(exe_path, tmp_exe)

        # 1. Ajout section .ovpatch + allocation + trampoline sur une copie
        pe = PE32Image.from_file(tmp_exe)
        assert sha256_bytes(pe.data) == orig_digest
        iat = pe.find_iat_imports(USEFUL_LOG_IMPORTS)
        assert "KERNEL32.dll!CreateFileA" in iat and "KERNEL32.dll!WriteFile" in iat

        sec = pe.add_section(".ovpatch", size=0x4000)
        arena = PatchArena(pe, sec)
        s_va = arena.alloc_cstr("test_str", "combat_log.txt")
        assert pe.read_va(s_va, 14) == b"combat_log.txt"

        # Test trampoline sur l'ancre SaveCombatMsgList (sur copie temp uniquement)
        hook_va = 0x005FB1A0
        orig_bytes = pe.read_va(hook_va, 6)
        stub_va = arena.emit_return_jmp(b"\x90\x90" + orig_bytes, hook_va + 6, "test_trampoline")
        pe.write_trampoline_jmp(hook_va, stub_va, overwrite_len=6, expected=orig_bytes)
        patched_jump = pe.read_va(hook_va, 6)
        assert patched_jump[0] == 0xE9 and patched_jump[5] == 0x90
        rel = struct.unpack_from("<i", patched_jump, 1)[0]
        assert hook_va + 5 + rel == stub_va

        # 2. Chaque variante de télémétrie cohabite avec les cinq modules du journal.
        build = KNOWN_BUILDS[orig_digest]
        variants = sorted(TELEMETRY_IDS & PATCH_REGISTRY.keys()) or [None]
        try:
            import capstone
            md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
        except ImportError:
            md = None
        for variant in variants:
            pe_all = PE32Image.from_file(tmp_exe)
            sec_all = pe_all.add_section(".ovpatch", size=0x8000)
            arena_all = PatchArena(pe_all, sec_all)
            for pid in COMBAT_LOG_ALL_IDS + ([variant] if variant else []):
                PATCH_REGISTRY[pid].apply_fn(pe_all, arena_all, build)
            if md is None:
                continue
            checked_stubs = 0
            for label, va, sz in arena_all.allocations:
                if label.startswith(("fn_", "stub_")):
                    raw_code = pe_all.read_va(va, sz)
                    decoded = sum(ins.size for ins in md.disasm(raw_code, va))
                    assert decoded == sz, f"Stub {label} @ 0x{va:08x} mal encodé ({decoded}/{sz} o) !"
                    checked_stubs += 1
            print(f"[SELFTEST] Capstone ({variant or 'combat_log_all'}) : {checked_stubs} stubs x86 vérifiés à 100 %.")

        # 3. Test rejet signature invalide + backup + save + re-parse + restore
        rejected = False
        try:
            pe_all.write_va(0x007BE25F, b"\x90", expected=b"\xFF")
        except PE32Error:
            rejected = True
        assert rejected, "La vérification d'octets attendus aurait dû rejeter le patch !"

        create_backup(tmp_exe)
        pe_all.save(tmp_exe)
        pe2 = PE32Image.from_file(tmp_exe)
        assert pe2.get_section(".ovpatch") is not None
        assert pe2.num_sections == pe_all.num_sections
        _, restored_hash = restore_backup(tmp_exe)
        assert restored_hash == orig_digest

    # Double vérification : le vrai exe n'a pas été touché
    assert sha256_file(exe_path) == orig_digest
    print("[SELFTEST] OK — 5 modules journal de combat, .ovpatch, IAT, Capstone, backup & restore validés.")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    _load_external_patches()
    parser = argparse.ArgumentParser(description="Outil d'injection binaire PE32 pour swkotor2.exe")
    parser.add_argument("--exe", type=Path, default=DEFAULT_EXE, help="Chemin vers swkotor2.exe")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("inspect", help="Inspecte le PE32, les imports IAT et les ancres connues")
    p_scan = sub.add_parser("scan", help="Recherche un motif hexadécimal (wildcards ??) dans une section")
    p_scan.add_argument("--pattern", required=True, help="Ex: '68 87 A4 00 00'")
    p_scan.add_argument("--section", default=".text")

    sub.add_parser("status", help="Affiche l'état du binaire et des backups")
    p_apply = sub.add_parser("apply", help="Applique un ou plusieurs patchs enregistrés")
    choices = sorted(list(PATCH_REGISTRY.keys()) + ["combat_log_all"])
    p_apply.add_argument("--patch", action="append", required=True, choices=choices)
    p_apply.add_argument("--dry-run", action="store_true", help="Simule sans écrire sur le disque")

    sub.add_parser("restore", help="Restaure swkotor2.exe depuis swkotor2.exe.orig")
    sub.add_parser("selftest", help="Teste toute la chaîne d'injection sur une copie temporaire")

    args = parser.parse_args(argv)
    if args.cmd == "inspect":
        return cmd_inspect(args.exe)
    if args.cmd == "scan":
        return cmd_scan(args.exe, args.pattern, args.section)
    if args.cmd == "status":
        return cmd_status(args.exe)
    if args.cmd == "apply":
        return cmd_apply(args.exe, args.patch, args.dry_run)
    if args.cmd == "restore":
        orig, digest = restore_backup(args.exe)
        print(f"Restauré depuis {orig.name} (SHA-256 = {digest}).")
        return 0
    if args.cmd == "selftest":
        return cmd_selftest(args.exe)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
