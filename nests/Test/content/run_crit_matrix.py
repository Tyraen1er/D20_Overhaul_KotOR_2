"""Orchestrateur batch de la matrice de validation en jeu des critiques portables (`005ebo` / `103per`).

Exécuter avec le Python système (qui a `PIL`, `mss`, `requests`, `win32gui`) :
  python nests/Test/content/run_crit_matrix.py <lot1> [lot2 ...]

Chaque lot :
  1. Appelle `prepare_crit_scenario.py` (via `.venv\\Scripts\\python.exe`) pour préparer `000099 - TEST_AUTO`.
  2. Recharge `000099 - TEST_AUTO` en jeu (`macro load_first_save`, `from_ingame=True`, heartbeat 6.8s inclus).
  3. Enchaîne les rounds de combat nécessaires en vérifiant `game_state.txt`, `combat_log.txt` et `feedback_log.txt`.
  4. Enregistre les journaux bruts et résumés dans `%TEMP%\\kotor2_crit_campaign\\<lot>.json` / `*_combat.txt` / `*_feedback.txt`.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
VENV_PY = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
PREP_SCRIPT = SCRIPT_DIR / "prepare_crit_scenario.py"
OUT_DIR = Path(r"C:\Users\emman\AppData\Local\Temp\kotor2_crit_campaign")
OUT_DIR.mkdir(parents=True, exist_ok=True)

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import kotor2_driver as drv  # noqa: E402


def _prep(args: list[str]) -> str:
    cmd = [str(VENV_PY), str(PREP_SCRIPT), *args]
    res = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, check=True)
    return res.stdout.strip()


def _target_enemy(url: str, needle: str = "sith", max_tries: int = 8) -> dict[str, Any]:
    g = drv.read_game_state()
    if needle in (g.get("target_name") or "").lower():
        return g
    for _ in range(max_tries):
        drv.do_press("e", hold=0.07, remote_url=url)
        time.sleep(0.22)
        g = drv.read_game_state()
        if needle in (g.get("target_name") or "").lower():
            return g
    return g


def _parse_summary(combat_txt: str, feedback_txt: str) -> dict[str, Any]:
    # Exemples de lignes combat_log FR/EN
    c_lines = [ln.strip() for ln in combat_txt.splitlines() if ln.strip()]
    f_lines = [ln.strip() for ln in feedback_txt.splitlines() if ln.strip()]

    mod_hits = sum(1 for ln in f_lines if "Critique !" in ln)
    mod_fails = sum(1 for ln in f_lines if "Critique échoué." in ln or "Critique ?chou?." in ln)
    nat_crits = sum(
        1 for ln in c_lines
        if ("décomposition du critique possible" in ln.lower() or "critical hit" in ln.lower() or "critique !" in ln.lower())
        and "d20-overhaul" not in ln.lower()
    )
    unstoppable_lines = [
        ln for ln in c_lines
        if re.search(r"points de dégâts à \d+ \(\d+ - (?:contondants|acide|acid)\)", ln, re.IGNORECASE)
        or re.search(r"(unstoppable|inarrêtable|inarretable|implacable)", ln, re.IGNORECASE)
    ]
    # Compter les attaques de l'Exilé (Ilmiane) en ignorant le préfixe [HH:MM:SS]
    pc_attacks = [
        ln for ln in c_lines
        if re.search(r"\] (?:\[[^\]]+\] )?Ilmiane (?:réussit|rate) son attaque", ln)
    ]
    pc_hits = [ln for ln in pc_attacks if "réussit son attaque" in ln]
    pc_nat20 = [ln for ln in pc_attacks if "coup au but automatique" in ln.lower()]
    return {
        "combat_lines": len(c_lines),
        "feedback_lines": len(f_lines),
        "pc_attacks": len(pc_attacks),
        "pc_hits_est": len(pc_hits),
        "pc_nat20_est": len(pc_nat20),
        "mod_crit_ok": mod_hits,
        "mod_crit_fail": mod_fails,
        "nat_crits_est": nat_crits,
        "unstoppable_lines": len(unstoppable_lines),
    }


def _reload_save(url: str) -> dict[str, Any]:
    drv.mark_all_logs()
    res = drv.run_ui_macro("load_first_save", args={"from_ingame": True}, remote_url=url)
    return res["game_state"]


def _fight_until(
    url: str,
    *,
    needle: str = "sith",
    max_batches: int = 8,
    rounds_per_batch: int = 4,
    stop_crit_ok: int = 0,
    stop_crit_fail: int = 0,
    stop_threats: int = 0,
    stop_nat20: int = 0,
    stop_attacks: int = 0,
    action_key: str = "1",
    step_duration: float = 4.0,
) -> tuple[str, str, dict[str, Any]]:
    drv.mark_all_logs()
    g = _target_enemy(url, needle)
    # Pause puis attaque si besoin
    all_c: list[str] = []
    all_f: list[str] = []
    for b in range(max_batches):
        if g.get("hp", 1) <= 0:
            break
        r = drv.run_combat_rounds(
            rounds=rounds_per_batch,
            action_key=action_key,
            step_duration=step_duration,
            remote_url=url,
        )
        if r["combat_log_diff"].strip():
            all_c.append(r["combat_log_diff"])
        if r["feedback_log_diff"].strip():
            all_f.append(r["feedback_log_diff"])
        g = r["game_state"]
        c_txt = "\n".join(all_c)
        f_txt = "\n".join(all_f)
        s = _parse_summary(c_txt, f_txt)
        print(
            f"  [b{b}] stop={r['stop_reason']} atk={s['pc_attacks']} hit~={s['pc_hits_est']} "
            f"20={s['pc_nat20_est']} ok={s['mod_crit_ok']} fail={s['mod_crit_fail']} "
            f"natC={s['nat_crits_est']} unst={s['unstoppable_lines']} "
            f"pcHP={g.get('hp')}/{g.get('max_hp')} tHP={g.get('target_hp')}/{g.get('target_max_hp')}",
            flush=True,
        )
        if stop_crit_ok and s["mod_crit_ok"] >= stop_crit_ok:
            break
        if stop_crit_fail and s["mod_crit_fail"] >= stop_crit_fail:
            break
        if stop_threats and (s["mod_crit_ok"] + s["mod_crit_fail"]) >= stop_threats:
            break
        if stop_nat20 and s["pc_nat20_est"] >= stop_nat20:
            break
        if stop_attacks and s["pc_attacks"] >= stop_attacks:
            break
        if r["stop_reason"] == "COMBAT_ENDED":
            g = _target_enemy(url, needle)
            if not g.get("target_valid"):
                break
    return "\n".join(all_c), "\n".join(all_f), g


def _save_lot(lot: str, meta: dict[str, Any], c_txt: str, f_txt: str, g_end: dict[str, Any]) -> dict[str, Any]:
    summary = _parse_summary(c_txt, f_txt)
    (OUT_DIR / f"{lot}_combat.txt").write_text(c_txt, encoding="utf-8")
    (OUT_DIR / f"{lot}_feedback.txt").write_text(f_txt, encoding="utf-8")
    payload = {
        "lot": lot,
        "meta": meta,
        "summary": summary,
        "end_state": {k: g_end.get(k) for k in ("module", "hp", "max_hp", "combat", "target_name", "target_hp", "target_max_hp")},
    }
    (OUT_DIR / f"{lot}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"=== LOT {lot} DONE === {summary}", flush=True)
    return payload


def run_lot(lot: str, url: str) -> dict[str, Any]:
    print(f"\n>>> STARTING LOT {lot} <<<", flush=True)
    if lot == "4a_low":
        prep = _prep([
            "avant-combat", "--name", "CRIT_4A_LOW",
            "--clean-inv", "--inv", "w_blaste_03+keen",
            "--clear-equip", "--equip", "right=w_blaste_03+keen",
            "--feats", "251", "252", "253", "140",
            "--dex", "24", "--con", "26", "--pc-hitdie", "100", "--pc-hp", "600",
            "--npc-tag", "sith_boarder", "--npc-hp", "600", "--npc-ac", "10", "--npc-nat-ac", "0", "--npc-dex", "10", "--npc-disarm",
            "--teleport", "52.8", "53.5", "1.80", "--face", "53.05", "48.16",
        ])
        print(prep)
        gs0 = _reload_save(url)
        print("Loaded:", gs0.get("hp"), gs0.get("max_hp"), "target=", gs0.get("target_name"), gs0.get("target_hp"), gs0.get("target_max_hp"))
        c_txt, f_txt, ge = _fight_until(url, max_batches=6, rounds_per_batch=4, stop_crit_ok=6, stop_attacks=26)
        # Capture J Messages + Combat tabs while still fresh!
        drv.do_press("j", hold=0.08, remote_url=url)
        time.sleep(0.7)
        drv.do_capture(grid=False, remote_url=url).save(OUT_DIR / "4a_low_journal.png")
        drv.do_press("esc", hold=0.08, remote_url=url)
        return _save_lot(lot, {"desc": "Blaster w_blaste_03+keen + Duel III vs AC 10"}, c_txt, f_txt, ge)

    if lot == "4a_natac":
        # High NaturalAC (18 -> total ~28), low Dex (10). PC Dex=22 (+6) + BAB 7 + ~2 = +15 -> hits on ~13-20
        prep = _prep([
            "avant-combat", "--name", "CRIT_4A_NATAC",
            "--clean-inv", "--inv", "w_blaste_03+keen",
            "--clear-equip", "--equip", "right=w_blaste_03+keen",
            "--feats", "251", "252", "253", "140",
            "--dex", "22", "--con", "26", "--pc-hitdie", "100", "--pc-hp", "600",
            "--npc-tag", "sith_boarder", "--npc-hp", "600", "--npc-ac", "28", "--npc-nat-ac", "18", "--npc-dex", "10", "--npc-disarm",
            "--teleport", "52.8", "53.5", "1.80", "--face", "53.05", "48.16",
        ])
        print(prep)
        _reload_save(url)
        c_txt, f_txt, ge = _fight_until(url, max_batches=12, rounds_per_batch=5, stop_threats=14, stop_attacks=48)
        return _save_lot(lot, {"desc": "Blaster vs NaturalAC=18 Dex=10"}, c_txt, f_txt, ge)

    if lot == "4a_dexac":
        # High Dex (42 -> +16 mod -> total ~26), NaturalAC=0. PC Dex=22 (+6)
        prep = _prep([
            "avant-combat", "--name", "CRIT_4A_DEXAC",
            "--clean-inv", "--inv", "w_blaste_03+keen",
            "--clear-equip", "--equip", "right=w_blaste_03+keen",
            "--feats", "251", "252", "253", "140",
            "--dex", "22", "--con", "26", "--pc-hitdie", "100", "--pc-hp", "600",
            "--npc-tag", "sith_boarder", "--npc-hp", "600", "--npc-ac", "26", "--npc-nat-ac", "0", "--npc-dex", "42", "--npc-disarm",
            "--teleport", "52.8", "53.5", "1.80", "--face", "53.05", "48.16",
        ])
        print(prep)
        _reload_save(url)
        c_txt, f_txt, ge = _fight_until(url, max_batches=12, rounds_per_batch=5, stop_threats=14, stop_attacks=48)
        drv.do_press("j", hold=0.08, remote_url=url)
        time.sleep(0.7)
        drv.do_capture(grid=False, remote_url=url).save(OUT_DIR / "4a_dexac_journal.png")
        drv.do_press("esc", hold=0.08, remote_url=url)
        return _save_lot(lot, {"desc": "Blaster vs NaturalAC=0 Dex=42 (+16)"}, c_txt, f_txt, ge)

    if lot == "4b_shien":
        prep = _prep([
            "avant-combat", "--name", "CRIT_4B_SHIEN",
            "--clean-inv", "--inv", "g_w_lghtsbr01",
            "--clear-equip", "--equip", "right=g_w_lghtsbr01",
            "--feats", "43", "251", "252", "253",
            "--spells", "258", "260", "261", "262", "264", "--current-form", "262",
            "--str", "26", "--con", "26", "--pc-hitdie", "200", "--pc-hp", "1000",
            "--npc-tag", "sith_boarder", "--npc-hp", "600", "--npc-ac", "10", "--npc-nat-ac", "0", "--npc-dex", "10", "--npc-disarm",
            "--teleport", "52.8", "51.0", "1.80", "--face", "53.05", "48.16",
        ])
        print(prep)
        _reload_save(url)
        drv.do_capture(grid=True, remote_url=url).save(OUT_DIR / "4b_shien_hud.png")
        c_txt, f_txt, ge = _fight_until(url, max_batches=6, rounds_per_batch=4, stop_crit_ok=5, stop_attacks=22)
        return _save_lot(lot, {"desc": "Saber g_w_lghtsbr01 + Shien 262 + Duel III"}, c_txt, f_txt, ge)

    if lot == "4b_ataru":
        prep = _prep([
            "avant-combat", "--name", "CRIT_4B_ATARU",
            "--clean-inv", "--inv", "g_w_lghtsbr01",
            "--clear-equip", "--equip", "right=g_w_lghtsbr01",
            "--feats", "43", "251", "252", "253",
            "--spells", "258", "260", "261", "262", "264", "--current-form", "261",
            "--str", "26", "--con", "26", "--pc-hitdie", "200", "--pc-hp", "1000",
            "--npc-tag", "sith_boarder", "--npc-hp", "600", "--npc-ac", "10", "--npc-nat-ac", "0", "--npc-dex", "10", "--npc-disarm",
            "--teleport", "52.8", "51.0", "1.80", "--face", "53.05", "48.16",
        ])
        print(prep)
        _reload_save(url)
        drv.do_capture(grid=True, remote_url=url).save(OUT_DIR / "4b_ataru_hud.png")
        c_txt, f_txt, ge = _fight_until(url, max_batches=10, rounds_per_batch=4, stop_nat20=2, stop_attacks=36)
        return _save_lot(lot, {"desc": "Saber g_w_lghtsbr01 + Ataru 261 + Duel III"}, c_txt, f_txt, ge)

    if lot == "4b_juyo":
        prep = _prep([
            "avant-combat", "--name", "CRIT_4B_JUYO",
            "--clean-inv", "--inv", "g_w_lghtsbr01",
            "--clear-equip", "--equip", "right=g_w_lghtsbr01",
            "--feats", "43", "251", "252", "253",
            "--spells", "258", "260", "261", "262", "264", "--current-form", "264",
            "--str", "22", "--con", "26", "--pc-hitdie", "200", "--pc-hp", "1000",
            "--npc-tag", "sith_boarder", "--npc-hp", "600", "--npc-ac", "24", "--npc-nat-ac", "14", "--npc-dex", "10", "--npc-disarm",
            "--teleport", "52.8", "51.0", "1.80", "--face", "53.05", "48.16",
        ])
        print(prep)
        _reload_save(url)
        drv.do_capture(grid=True, remote_url=url).save(OUT_DIR / "4b_juyo_hud.png")
        c_txt, f_txt, ge = _fight_until(url, max_batches=8, rounds_per_batch=4, stop_threats=8, stop_attacks=28)
        return _save_lot(lot, {"desc": "Saber g_w_lghtsbr01 + Juyo 264 vs AC 24"}, c_txt, f_txt, ge)

    if lot == "4c_dw":
        # Right: w_melee_05+keen (x2, 0 massive crit); Left: w_melee_11+keen+mc:83:13 (BaseItem=1 profile 302, +2d10 massive crit!)
        prep = _prep([
            "avant-combat", "--name", "CRIT_4C_DW",
            "--clean-inv", "--inv", "w_melee_05+keen", "w_melee_11+keen+mc:83:13",
            "--clear-equip", "--equip", "right=w_melee_05+keen", "left=w_melee_11+keen+mc:83:13",
            "--feats", "3", "9", "85", "11", "91", "245", "246", "247",
            "--str", "28", "--con", "26", "--pc-hitdie", "200", "--pc-hp", "1000",
            "--npc-tag", "sith_boarder", "--npc-hp", "600", "--npc-ac", "10", "--npc-nat-ac", "0", "--npc-dex", "10", "--npc-disarm",
            "--teleport", "52.8", "51.0", "1.80", "--face", "53.05", "48.16",
        ])
        print(prep)
        _reload_save(url)
        c_txt, f_txt, ge = _fight_until(url, max_batches=6, rounds_per_batch=3, stop_crit_ok=8, stop_attacks=32)
        return _save_lot(lot, {"desc": "Dual-wield R=w_melee_05+keen(0MC) L=w_melee_11+keen+2d10MC"}, c_txt, f_txt, ge)

    if lot == "4d_bare":
        prep = _prep([
            "avant-combat", "--name", "CRIT_4D_BARE",
            "--clean-inv",
            "--clear-equip",
            "--feats", "8", "19", "81", "251", "252", "253",
            "--str", "28", "--con", "26", "--pc-hitdie", "200", "--pc-hp", "1000",
            "--npc-tag", "sith_boarder", "--npc-hp", "600", "--npc-ac", "10", "--npc-nat-ac", "0", "--npc-dex", "10", "--npc-disarm",
            "--teleport", "52.8", "51.0", "1.80", "--face", "53.05", "48.16",
        ])
        print(prep)
        _reload_save(url)
        c_txt, f_txt, ge = _fight_until(url, max_batches=7, rounds_per_batch=4, stop_attacks=26)
        return _save_lot(lot, {"desc": "Unarmed bare (no gloves) + Duel III + Master CS"}, c_txt, f_txt, ge)

    if lot == "4d_gloves":
        prep = _prep([
            "avant-combat", "--name", "CRIT_4D_GLOVES",
            "--clean-inv", "--inv", "a_gloves_01",
            "--clear-equip", "--equip", "hands=a_gloves_01",
            "--feats", "8", "19", "81", "251", "252", "253",
            "--str", "28", "--con", "26", "--pc-hitdie", "200", "--pc-hp", "1000",
            "--npc-tag", "sith_boarder", "--npc-hp", "600", "--npc-ac", "10", "--npc-nat-ac", "0", "--npc-dex", "10", "--npc-disarm",
            "--teleport", "52.8", "51.0", "1.80", "--face", "53.05", "48.16",
        ])
        print(prep)
        _reload_save(url)
        c_txt, f_txt, ge = _fight_until(url, max_batches=8, rounds_per_batch=4, stop_nat20=1, stop_attacks=28)
        return _save_lot(lot, {"desc": "Unarmed WITH gloves (a_gloves_01) + Duel III + Master CS"}, c_txt, f_txt, ge)

    raise ValueError(f"Lot inconnu: {lot}")


def main() -> int:
    lots = sys.argv[1:]
    if not lots:
        print("Usage: python run_crit_matrix.py <lot1> [lot2 ...]")
        return 1
    url = drv.resolve_remote_url("auto")
    if not url:
        raise RuntimeError("kotor2_driver_server injoignable sur :8081")
    for lot in lots:
        run_lot(lot, url)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
