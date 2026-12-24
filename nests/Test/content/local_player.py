"""Orchestrateur de jeu 100 % autonome v2 pour le LLM local (Basalt + Mistral 5 Nano).

Optimisations majeures v2 :
  1. Télémétrie moteur & Feedback (`game_state.txt` + `feedback_log.txt` + `combat_log.txt`)
     pré-digérée en HUD textuel clair à chaque tour (0 OCR nécessaire sur les chiffres/états).
  2. Briefing de Carte sectorisée (`sector_map.py`) avec secteur courant du PJ, azimuts relatifs
     (DEVANT/GAUCHE/DROITE/DERRIÈRE + distance en m) et mini-grille ASCII.
  3. Primitives de déplacement et de combat exécutées côté Python sans LLM :
       - `navigate`      : rejoint un secteur (`J5`), un POI (`workbench`, `ennemi`) ou `(x, y)`
       - `advance_scan`  : avance en couloir avec rebond anti-mur automatique (0 chute possible)
       - `combat_rounds` : enchaîne N rounds de combat pause-pas en 1 seul tour LLM
       - `macro`         : exécute en 1,5 s les séquences UI (`equip_slot`, `toggle_solo`, etc.)
  4. Garde-fou *Screen-Diff* (`%` de changement visuel) pour briser instantanément tout clic mort.
  5. Tours rapides texte-seul optionnels pendant les phases intermédiaires de combat lorsque
     `game_state.txt` + journaux fournissent 100 % de l'information, tout en enregistrant
     chaque capture PNG de trace et en préservant le cache KV de Basalt (`SYSTEM_PROMPT` invariant).

Usage :
  python nests/Test/content/local_player.py --goal "Équipe la vibro-lame, rejoins les ennemis et fais 3 rounds de combat." --max-steps 10 --out-dir "$env:TEMP\\kotor2_auto_run"
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import requests
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import basalt_vision  # noqa: E402
import kotor2_driver as drv  # noqa: E402
import sector_map  # noqa: E402

MANUAL_PATH = SCRIPT_DIR.parent / "documentation" / "manuel_jeu_llm.md"
DRIVER_URL = "http://127.0.0.1:8081"
BASALT_URL = "http://127.0.0.1:8080"

SYSTEM_PROMPT_TEMPLATE = """Tu es un joueur autonome expert qui teste KotOR 2 (version FR, fenêtré 1024x768) à l'aide :
- d'un HUD textuel temps réel (`game_state.txt`), d'une carte sectorisée (`A1..X12`), de `combat_log.txt` et de `feedback_log.txt` ;
- et de captures d'écran 1024x768 (avec grille cyan tous les 100 px lorsque jointes).

Tu DOIS répondre UNIQUEMENT avec un objet JSON valide (sans texte ni balise autour), au format exact :
{
  "screen": "état très court de l'écran / situation",
  "thought": "courte réflexion orientée efficacité",
  "actions": [
    {"action": "navigate | advance_scan | combat_rounds | macro | press | click | step | heartbeat | wait | done | blocked", "args": { ... }}
  ]
}

Actions haut niveau (À PRIVILÉGIER — remplacent 4 à 8 tours manuels) :
- "navigate"      : {"target": "J5 | workbench | etabli | ennemi | <tag_poi>", "stop_dist": 2.2}
                    (ou {"x": 53.0, "y": 48.2, "stop_dist": 2.2} — pilote automatiquement le PJ sur la carte sectorisée avec contournement des murs et arrêt immédiat si un combat/auto-pause se déclenche)
- "advance_scan"  : {"seconds": 5.0, "interact": true}
                    (avance par impulsions avec rebond contre les murs et arrêt dès qu'un combat ou une interaction se déclenche)
- "combat_rounds" : {"rounds": 3, "key": "1", "step_duration": 4.2}
                    (enchaîne 1 à 6 rounds de combat pause-pas avec la touche '1'=Attaque, '2'=Force ou '3'=Grenade, et retourne toutes les lignes de combat_log.txt + feedback_log.txt d'un coup)
- "macro"         : {"name": "equip_slot", "slot": "arme_droite|arme_gauche|corps|gants|ceinture|implant|tete|bras_gauche|bras_droit", "row": 2, "heartbeat": true}
                    ou {"name": "toggle_solo"} | {"name": "calibrate_map"} | {"name": "load_first_save", "from_ingame": false}

Actions atomiques :
- "press"     : {"key": "u|i|c|p|j|m|esc|space|enter|r|w|s|a|d|q|e|1|2|3|4|5|6|tab", "hold": 0.08}
- "click"     : {"x": 280, "y": 320, "double": false}  (coordonnées pixels 1024x768)
- "step"      : {"duration": 4.0, "no_unpause": false, "no_repause": false}  (la parité Space est gérée automatiquement si game_state est actif)
- "heartbeat" : {"seconds": 6.8}
- "wait"      : {"seconds": 2.0}
- "done"      : {"status": "PASS|FAIL", "summary": "constat factuel précis citant combat_log.txt et/ou feedback_log.txt"}
- "blocked"   : {"reason": "raison précise du blocage après 2 tentatives différentes"}

Règles strictes :
1. Pour te déplacer hors combat, utilise TOUJOURS `navigate` (vers un POI/secteur de la carte) ou `advance_scan` plutôt que de tâtonner avec `w`/`a`/`d` tour par tour. Active `toggle_solo` si un compagnon gêne dans un couloir.
2. En combat, utilise `combat_rounds` (pour échantillonner plusieurs attaques rapidement) ou le clavier (`q`/`e`, `1`..`6`, `step`). Ne clique jamais sur un ennemi 3D à la souris.
3. Si une ALERTE SCREEN-DIFF signale que l'écran n'a presque pas bougé (< 1 %), ne répète JAMAIS la même action : change de méthode ou utilise `navigate` / `blocked`.
4. `combat_log.txt` et `feedback_log.txt` font seuls foi pour les jets, DD, critiques et dégâts. Dès que l'objectif complet est vérifié, renvoie immédiatement `done`.
5. Attends un nouveau tour pour juger le résultat d'une action. Utilise `done` seul.

=== MANUEL DE RÉFÉRENCE KOTOR 2 (1024x768) ===
{manual}
"""


def extract_json_object(raw: str) -> dict[str, Any]:
    text = (raw or "").strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        obj = json.loads(text[start : end + 1])
        if isinstance(obj, dict):
            return obj
    raise ValueError(f"Impossible d'extraire un JSON valide depuis : {raw!r}")


def ask_text_only(
    prompt: str,
    *,
    base_url: str,
    system_prompt: str,
    effort: str = "low",
    max_tokens: int = 420,
    timeout: float = 120.0,
) -> dict[str, Any]:
    """Tour rapide sans image (~3–6 s au lieu de ~30 s) en réutilisant le prefix KV cache."""
    model_id = basalt_vision.get_default_model_id(base_url)
    payload: dict[str, Any] = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
        "max_tokens": max_tokens,
        "reasoning_effort": effort,
    }
    t0 = time.perf_counter()
    r = requests.post(f"{base_url.rstrip('/')}/v1/chat/completions", json=payload, timeout=timeout)
    r.raise_for_status()
    elapsed = time.perf_counter() - t0
    data = r.json()
    msg = data["choices"][0]["message"]
    return {
        "model": model_id,
        "elapsed_s": round(elapsed, 2),
        "content": msg.get("content") or "",
        "usage": data.get("usage", {}),
    }


def execute_action(
    driver_url: str,
    action: str,
    args: dict[str, Any],
    map_path: Path,
) -> tuple[str, str, str]:
    """Exécute l'action via `kotor2_driver` (:8081). Retourne (résumé, combat_diff, feedback_diff)."""
    act = action.strip().lower()

    if act == "navigate":
        res = drv.navigate_to(
            target=args.get("target"),
            x=float(args["x"]) if "x" in args and args["x"] is not None else None,
            y=float(args["y"]) if "y" in args and args["y"] is not None else None,
            stop_dist=float(args.get("stop_dist", 2.2)),
            max_seconds=float(args.get("max_seconds", 18.0)),
            stop_on_combat=bool(args.get("stop_on_combat", True)),
            map_path=map_path,
            remote_url=driver_url,
        )
        summary = (
            f"navigate(goal={res.get('goal', {}).get('label', args.get('target'))}) -> "
            f"{res.get('stop_reason')} en {res.get('elapsed_s')}s "
            f"(secteur={res.get('end_sector')}, rebonds={res.get('wall_bounces', 0)})"
        )
        return summary, str(res.get("combat_log_diff", "")), str(res.get("feedback_log_diff", ""))

    if act == "advance_scan":
        res = drv.advance_and_scan(
            max_seconds=float(args.get("seconds", 5.5)),
            try_interact=bool(args.get("interact", True)),
            remote_url=driver_url,
        )
        summary = (
            f"advance_scan({res.get('elapsed_s')}s) -> {res.get('stop_reason')} "
            f"(rebonds={res.get('wall_bounces', 0)})"
        )
        return summary, str(res.get("combat_log_diff", "")), str(res.get("feedback_log_diff", ""))

    if act == "combat_rounds":
        res = drv.run_combat_rounds(
            rounds=int(args.get("rounds", 3)),
            action_key=str(args.get("key", "1")),
            step_duration=float(args.get("step_duration", 4.2)),
            remote_url=driver_url,
        )
        summary = (
            f"combat_rounds(rounds={res.get('rounds_executed')}, key={args.get('key', '1')!r}) -> "
            f"{res.get('stop_reason')}"
        )
        return summary, str(res.get("combat_log_diff", "")), str(res.get("feedback_log_diff", ""))

    if act == "macro":
        mname = str(args.get("name", "")).strip()
        drv.run_ui_macro(mname, args={**args, "map_json": str(map_path)}, remote_url=driver_url)
        diffs = drv.diff_all_logs(advance=True)
        return f"macro({mname!r}) OK", diffs["combat_log"], diffs["feedback_log"]

    if act == "press":
        key = str(args.get("key", "")).strip().lower()
        hold = float(args.get("hold", 0.08))
        drv.do_press(key, hold=hold, remote_url=driver_url)
        time.sleep(0.45)
        diffs = drv.diff_all_logs(advance=True)
        return f"press({key!r}, hold={hold}s) OK", diffs["combat_log"], diffs["feedback_log"]

    if act == "click":
        x = float(args["x"])
        y = float(args["y"])
        double = bool(args.get("double", False))
        button = str(args.get("button", "left"))
        drv.do_click(x, y, double=double, button=button, remote_url=driver_url)
        time.sleep(0.55)
        diffs = drv.diff_all_logs(advance=True)
        return f"click({int(x)}, {int(y)}, double={double}) OK", diffs["combat_log"], diffs["feedback_log"]

    if act == "step":
        duration = float(args.get("duration", 4.0))
        no_unpause = bool(args.get("no_unpause", False))
        no_repause = bool(args.get("no_repause", False))
        st = drv.smart_step(
            duration=duration,
            no_unpause=no_unpause,
            no_repause=no_repause,
            want_paused_after=not no_repause,
            remote_url=driver_url,
        )
        return (
            f"step({st['elapsed_s']}s, auto_paused={st['auto_paused_mid_step']}) OK",
            st["combat_log_diff"],
            st["feedback_log_diff"],
        )

    if act == "heartbeat":
        seconds = float(args.get("seconds", 6.8))
        st = drv.heartbeat(seconds, remote_url=driver_url)
        diffs = drv.diff_all_logs(advance=True)
        return f"heartbeat({st['elapsed_s']}s) OK", diffs["combat_log"], diffs["feedback_log"]

    if act == "wait":
        seconds = min(10.0, max(0.2, float(args.get("seconds", 1.5))))
        time.sleep(seconds)
        diffs = drv.diff_all_logs(advance=True)
        return f"wait({seconds}s) OK", diffs["combat_log"], diffs["feedback_log"]

    raise ValueError(f"Action inconnue : {action!r}")


def load_manual_text(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8")
    return "(manuel absent)"


def build_map_context(gs: dict[str, Any], map_path: Path) -> str:
    if not gs.get("fresh") or not gs.get("leader_valid") or gs.get("yaw_deg") is None:
        return "(position ou orientation du PJ indisponible)"
    if not map_path.exists():
        return "(carte sectorisée non chargée)"
    try:
        amap = sector_map.AreaSectorMap.load(map_path)
        # Si le jeu a changé de module par rapport au JSON, le signaler
        gs_mod = str(gs.get("module", "")).strip().lower()
        if gs_mod and amap.module and gs_mod != amap.module.lower():
            return f"(module changé : carte={amap.module} vs jeu={gs_mod})"
        return amap.format_llm_briefing(px=gs["x"], py=gs["y"], ox=gs["ox"], oy=gs["oy"], max_pois=7)
    except Exception as exc:
        return f"(erreur lecture carte sectorisée : {exc})"


def run_autonomous_loop(
    *,
    goal: str,
    max_steps: int,
    out_dir: Path,
    driver_url: str,
    basalt_url: str,
    effort: str,
    max_width: int,
    max_tokens: int,
    grid: bool,
    map_path: Path,
    always_vision: bool,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    manual = load_manual_text(MANUAL_PATH)
    system_prompt = SYSTEM_PROMPT_TEMPLATE.replace("{manual}", manual)

    # Marquer les offsets initiaux de combat_log.txt ET feedback_log.txt
    drv.mark_all_logs()

    history: list[dict[str, Any]] = []
    accumulated_combat: list[str] = []
    accumulated_feedback: list[str] = []

    def collect_pending_logs() -> None:
        # Des messages peuvent arriver pendant une capture ou l'inférence.
        pending = drv.diff_all_logs()
        accumulated_combat.extend(pending["combat_log"].splitlines())
        accumulated_feedback.extend(pending["feedback_log"].splitlines())

    prev_img: Image.Image | None = None
    last_screen_diff_pct: float | None = None

    final_result: dict[str, Any] = {
        "goal": goal,
        "status": "MAX_STEPS_REACHED",
        "summary": "",
        "steps": [],
        "combat_log": "",
        "feedback_log": "",
    }

    t_start = time.perf_counter()

    for step_idx in range(1, max_steps + 1):
        print(f"\n--- Tour {step_idx}/{max_steps} ---", flush=True)
        img_full = drv.do_capture(grid=grid, focus=True, remote_url=driver_url)
        cap_path = out_dir / f"step_{step_idx:02d}.png"
        img_full.save(cap_path, format="PNG")

        if prev_img is not None:
            last_screen_diff_pct = drv.compute_screen_diff_pct(prev_img, img_full, center_only=False)
        prev_img = img_full

        gs = drv.read_game_state()
        collect_pending_logs()
        gs_digest = drv.format_game_state_digest(gs)
        map_digest = build_map_context(gs, map_path)

        recent_hist = history[-8:]
        hist_lines = [
            f"  Tour {h['step']}: action={h['action']} -> {h['outcome']}"
            for h in recent_hist
        ]
        combat_tail = "\n".join(accumulated_combat[-16:]) if accumulated_combat else "(aucune ligne encore)"
        feedback_tail = "\n".join(accumulated_feedback[-14:]) if accumulated_feedback else "(aucune ligne encore)"

        diff_warning = ""
        if last_screen_diff_pct is not None:
            if last_screen_diff_pct < 0.9:
                diff_warning = (
                    f"⚠️ ALERTE SCREEN-DIFF : seulement {last_screen_diff_pct}% de l'image a changé depuis le tour précédent ! "
                    f"Ton action précédente n'a peut-être eu aucun effet visuel — ne la répète pas à l'identique.\n"
                )
            else:
                diff_warning = f"VARIATION VISUELLE DEPUIS LE TOUR PRÉCÉDENT : {last_screen_diff_pct}%\n"

        # Décider si ce tour peut être traité en mode rapide texte-seul (quand la télémétrie + logs disent tout en combat)
        use_fast_text = (
            (not always_vision)
            and step_idx > 1
            and (step_idx % 3 != 0)
            and drv.control_issue(gs) is None
            and gs.get("combat") is True
            and gs.get("screen") == "hud_ingame"
            and (last_screen_diff_pct is None or last_screen_diff_pct >= 0.9)
            and len(accumulated_combat) > 0
        )

        mode_note = (
            "MODE RAPIDE TEXTE-SEUL (combat actif suivi par télémétrie ; réfère-toi à ÉTAT MOTEUR et aux journaux)."
            if use_fast_text
            else "Regarde l'image ci-jointe + la télémétrie ci-dessus et renvoie UNIQUEMENT le JSON de ta prochaine action."
        )

        user_prompt = (
            f"OBJECTIF DU TEST : {goal}\n"
            f"TOUR ACTUEL : {step_idx} / {max_steps}\n"
            f"{diff_warning}"
            f"{gs_digest}\n"
            f"{map_digest}\n"
            f"HISTORIQUE DES ACTIONS PRÉCÉDENTES :\n"
            f"{chr(10).join(hist_lines) if hist_lines else '  (aucune action encore)'}\n"
            f"LIGNES RÉCENTES DE feedback_log.txt (SendMessageToPC / verdicts mod) :\n{feedback_tail}\n"
            f"LIGNES RÉCENTES DE combat_log.txt :\n{combat_tail}\n\n"
            f"{mode_note}"
        )

        if use_fast_text:
            res = ask_text_only(
                user_prompt,
                base_url=basalt_url,
                system_prompt=system_prompt,
                effort=effort,
                max_tokens=max_tokens,
                timeout=120.0,
            )
        else:
            img_send = img_full
            if max_width > 0 and img_full.width > max_width:
                ratio = max_width / float(img_full.width)
                img_send = img_full.resize(
                    (max_width, max(1, int(img_full.height * ratio))),
                    Image.Resampling.LANCZOS,
                )
            res = basalt_vision.ask_vision(
                img_send,
                user_prompt,
                base_url=basalt_url,
                system_prompt=system_prompt,
                effort=effort,
                max_tokens=max_tokens,
                timeout=180.0,
            )

        raw_reply = (res.get("content") or "").strip()
        elapsed_llm = res.get("elapsed_s", 0.0)
        tag_mode = "TEXT" if use_fast_text else "VISION"
        print(f"[Basalt {tag_mode} {elapsed_llm}s] {raw_reply}", flush=True)

        step_record: dict[str, Any] = {
            "step": step_idx,
            "mode": tag_mode,
            "capture": str(cap_path),
            "screen_diff_pct": last_screen_diff_pct,
            "game_state": gs if gs.get("available") else None,
            "llm_elapsed_s": elapsed_llm,
            "raw_reply": raw_reply,
        }

        try:
            decision = extract_json_object(raw_reply)
        except Exception as exc:
            step_record["error"] = f"JSON parse error: {exc}"
            step_record["action"] = "parse_error"
            step_record["args"] = {}
            step_record["outcome"] = f"ERREUR JSON ({exc}) - renvoie un JSON strict."
            history.append(step_record)
            final_result["steps"].append(step_record)
            continue

        raw_actions = decision.get("actions")
        if isinstance(raw_actions, list) and raw_actions:
            action_batch = [a for a in raw_actions if isinstance(a, dict)][:4]
        else:
            action_batch = [{"action": decision.get("action", ""), "args": decision.get("args", {})}]

        step_record["screen"] = decision.get("screen", "")
        step_record["thought"] = decision.get("thought", "")
        step_record["args"] = []

        outcomes: list[str] = []
        should_stop = False
        collect_pending_logs()
        for item in action_batch:
            act = str(item.get("action", "")).strip().lower()
            act_args = item.get("args") if isinstance(item.get("args"), dict) else {}
            if act == "done" and outcomes:
                break
            step_record["args"].append(item)

            if act == "done":
                status = str(act_args.get("status", "")).upper()
                if status not in ("PASS", "FAIL") or not str(act_args.get("summary", "")).strip():
                    outcomes.append("Résultat incomplet. Préciser le statut PASS ou FAIL et le constat.")
                    break
                outcomes.append("DONE")
                final_result["status"] = status
                final_result["summary"] = str(act_args.get("summary", ""))
                print(f"[DONE] status={final_result['status']} | {final_result['summary']}", flush=True)
                should_stop = True
                break

            if act == "blocked":
                outcomes.append("BLOCKED")
                final_result["status"] = "BLOCKED"
                final_result["summary"] = str(act_args.get("reason", "Blocage signalé par Mistral."))
                print(f"[BLOCKED] {final_result['summary']}", flush=True)
                should_stop = True
                break

            try:
                out_str, c_diff, f_diff = execute_action(driver_url, act, act_args, map_path)
                if c_diff.strip():
                    c_lines = c_diff.strip().splitlines()
                    accumulated_combat.extend(c_lines)
                    out_str += f" | combat_log +{len(c_lines)} lignes"
                if f_diff.strip():
                    f_lines = f_diff.strip().splitlines()
                    accumulated_feedback.extend(f_lines)
                    out_str += f" | feedback_log +{len(f_lines)} lignes"
                outcomes.append(out_str)
                print(f"[EXEC] {out_str}", flush=True)
                if act in ("navigate", "advance_scan", "combat_rounds", "step", "macro"):
                    break  # Relire l'état après une auto-pause ou un changement d'écran.
            except Exception as exc:
                err_str = f"ERREUR EXÉCUTION ({act}): {exc}"
                outcomes.append(err_str)
                print(f"[EXEC] {err_str}", flush=True)
                break

        step_record["action"] = "+".join(str(a.get("action", "")).strip().lower() for a in step_record["args"])
        step_record["outcome"] = " | ".join(outcomes)
        history.append(step_record)
        final_result["steps"].append(step_record)

        final_result["total_elapsed_s"] = round(time.perf_counter() - t_start, 2)
        final_result["combat_log"] = "\n".join(accumulated_combat)
        final_result["feedback_log"] = "\n".join(accumulated_feedback)
        (out_dir / "run_log.json").write_text(
            json.dumps(final_result, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        if should_stop:
            break

    final_result["total_elapsed_s"] = round(time.perf_counter() - t_start, 2)
    final_result["combat_log"] = "\n".join(accumulated_combat)
    final_result["feedback_log"] = "\n".join(accumulated_feedback)
    log_file = out_dir / "run_log.json"
    log_file.write_text(json.dumps(final_result, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n================ [WAKE_SUPERVISOR] ================", flush=True)
    print(f"STATUT   : {final_result['status']}", flush=True)
    print(f"TOURS    : {len(final_result['steps'])}/{max_steps} ({final_result['total_elapsed_s']}s)", flush=True)
    print(f"SYNTHÈSE : {final_result['summary']}", flush=True)
    print(f"JOURNAL  : {log_file}", flush=True)
    if accumulated_feedback:
        print("FEEDBACK_LOG (extrait) :", flush=True)
        for ln in accumulated_feedback[-8:]:
            print(f"  {ln}", flush=True)
    if accumulated_combat:
        print("COMBAT_LOG (extrait) :", flush=True)
        for ln in accumulated_combat[-10:]:
            print(f"  {ln}", flush=True)
    print("===================================================", flush=True)
    return final_result


def main() -> int:
    p = argparse.ArgumentParser(description="Boucle de jeu 100% autonome v2 Basalt + Mistral 5 Nano")
    p.add_argument("--goal", required=True, help="Consigne / objectif du test")
    p.add_argument("--max-steps", type=int, default=12, help="Nombre max de tours LLM")
    p.add_argument("--out-dir", default=str(Path(tempfile.gettempdir()) / "kotor2_auto_run"))
    p.add_argument("--driver-url", default=DRIVER_URL)
    p.add_argument("--basalt-url", default=BASALT_URL)
    p.add_argument("--map-json", default=str(sector_map.DEFAULT_MAP_JSON))
    p.add_argument("--effort", choices=("low", "high", "max"), default="low")
    p.add_argument("--max-width", type=int, default=512)
    p.add_argument("--max-tokens", type=int, default=420)
    p.add_argument("--no-grid", action="store_true")
    p.add_argument("--always-vision", action="store_true", help="Désactiver les tours rapides texte-seul en combat")
    args = p.parse_args()

    res = run_autonomous_loop(
        goal=args.goal,
        max_steps=args.max_steps,
        out_dir=Path(args.out_dir),
        driver_url=args.driver_url,
        basalt_url=args.basalt_url,
        effort=args.effort,
        max_width=args.max_width,
        max_tokens=args.max_tokens,
        grid=not args.no_grid,
        map_path=Path(args.map_json),
        always_vision=args.always_vision,
    )
    return 0 if res.get("status") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
