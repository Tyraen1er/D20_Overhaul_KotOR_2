"""Tests hors jeu. Avec --exe <swkotor2.exe.orig>, inclut l'export x86 sous Unicorn."""

import argparse
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PIL import Image

HERE = Path(__file__).resolve().parent
ORIGINAL = None

# Le Python du projet fournit Pillow et Unicorn. Aucun accès au bureau ni à Basalt.
with patch.dict(sys.modules, {name: Mock() for name in (
    "mss", "pyautogui", "requests", "win32con", "win32gui", "win32process"
)}):
    import kotor2_driver as drv
    import local_player as player
    import sector_map
    import validate_phase05 as live


class TelemetryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="k2_injector_test_")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.map_path = self.root / "map.json"
        self.map = sector_map.AreaSectorMap({
            "module": "005ebo", "pc": {"x": 2, "y": 2},
            "map_calib": {
                "world_pt1_x": 0, "world_pt1_y": 0, "world_pt2_x": 90, "world_pt2_y": 45,
                "map_pt1_x": 0, "map_pt1_y": 0, "map_pt2_x": 1, "map_pt2_y": 1,
            },
            "pois": [{"kind": "enemy", "tag": "Sith", "x": 7, "y": 2, "sector": "B1"}],
        })
        self.map.save(self.map_path)
        self.ms = 10000
        self.keys = []
        self.frame = {
            "tick": self.ms, "ingame": 1, "paused": 0, "pause_mask": 0, "solo": 1,
            "hud_visible": 1, "gui_panels": 1, "module": "005EBO", "leader_valid": 1,
            "combat": 0, "leader_x_mm": 2000, "leader_y_mm": 2000, "leader_z_mm": -250,
            "leader_ox_milli": 1000, "leader_oy_milli": 0, "leader_hp": 85,
            "leader_hp_max": 120, "leader_fp": 105, "leader_fp_max": 150,
            "target_valid": 1, "target_x_mm": 7000, "target_y_mm": 2000,
            "target_hp": 42, "target_hp_max": 60, "target_name": "Droïde = cible",
        }
        clock = Mock()
        clock.monotonic.side_effect = lambda: self.ms / 1000
        clock.sleep.side_effect = self.sleep
        self.enterContext(patch.multiple(
            drv, GAME_STATE_FILE=self.root / "game_state.txt", STATE_FILE=self.root / "offsets.json",
            FEEDBACK_LOG=self.root / "feedback_log.txt", COMBAT_LOG=self.root / "combat_log.txt",
            time=clock, _tick_ms=lambda: self.ms, do_press=self.press,
        ))
        self.write()

    def write(self, **changes):
        self.frame.update(changes)
        raw = "".join(f"{key}={value}\r\n" for key, value in self.frame.items())
        drv.GAME_STATE_FILE.write_bytes(raw.encode("cp1252"))

    def sleep(self, seconds):
        self.ms += max(1, round(1000 * seconds))
        if self.ms - self.frame["tick"] >= 200:
            self.write(tick=self.ms)

    def press(self, key, **kwargs):
        self.keys.append(key)
        if key == "space":
            self.frame["paused"] ^= 1
            self.frame["pause_mask"] ^= 2
        elif key == "w":
            self.frame["leader_x_mm"] += 2000
        elif key == "1":
            with drv.FEEDBACK_LOG.open("ab") as log:
                log.write("Critique confirmé.\r\n".encode("cp1252"))
        self.sleep(kwargs["hold"])

    def test_full_frame(self):
        gs = drv.read_game_state()
        self.assertEqual(len(gs["raw"]), 25)
        self.assertEqual((gs["z"], gs["yaw_deg"], gs["fp"]), (-0.25, 0, 105))
        hud = drv.format_game_state_digest(gs)
        self.assertIn("Droïde = cible | dist=5.0m | PV=42/60", hud)
        self.assertIn("DEVANT", player.build_map_context(gs, self.map_path))

    def test_partial_or_mixed_frame(self):
        raw = drv.GAME_STATE_FILE.read_bytes()
        for partial in (raw[:-3], raw.split(b"target_name")[0], raw + b"target_valid=0\r\n",
                        raw.replace(b"paused=0", b"paused=1"), raw.replace(b"tick=10000", b"tick=?")):
            self.assertFalse(drv._snapshot_fields(partial))

    def test_rollover_and_expired_tick(self):
        self.ms = 40
        self.write(tick=2**32 - 60)
        self.assertEqual(drv.read_game_state()["age_s"], 0.1)
        self.ms = 5000
        self.assertFalse(drv.read_game_state()["fresh"])
        self.assertEqual(drv.navigate_to(target="B1", map_path=self.map_path)["stop_reason"],
                         "TELEMETRY_UNAVAILABLE")
        self.assertEqual(self.keys, [])

    def test_loading_and_engine_pause(self):
        drv.GAME_STATE_FILE.write_bytes(b"tick=10000\r\ningame=0\r\nleader_valid=0\r\ntarget_valid=0\r\n")
        self.assertNotIn("secteur A1", player.build_map_context(drv.read_game_state(), self.map_path))
        with self.assertRaisesRegex(RuntimeError, "NO_LEADER"):
            drv.smart_step()
        for mask in (1, 3):
            self.write(pause_mask=mask, paused=mask >> 1)
            with self.assertRaisesRegex(RuntimeError, "ENGINE_PAUSE"):
                drv.heartbeat()
        self.assertFalse(self.keys)

    def test_pause_transition_delayed_by_tick(self):
        self.write(paused=1, pause_mask=2)
        result = drv.smart_step(duration=0.4)
        self.assertTrue(result["game_state"]["paused"])
        self.assertEqual(self.keys, ["space", "space"])

    def test_auto_pause(self):
        def pause(seconds):
            self.sleep(seconds)
            self.write(paused=1, pause_mask=2)
        drv.time.sleep.side_effect = pause
        self.assertTrue(drv.smart_step()["auto_paused_mid_step"])
        self.assertEqual(self.keys, [])

    def test_auto_pause_in_first_frame_after_deadline(self):
        def delayed_pause(seconds):
            self.sleep(seconds)
            if self.ms >= 10200:
                self.write(paused=1, pause_mask=2)
        drv.time.sleep.side_effect = delayed_pause
        self.assertTrue(drv.smart_step(duration=0.1)["auto_paused_mid_step"])
        self.assertFalse(self.keys)

    def test_no_blind_retry(self):
        self.write(paused=1, pause_mask=2)
        with patch.object(drv, "do_press") as press, self.assertRaisesRegex(RuntimeError, "non confirmée"):
            drv.heartbeat()
        press.assert_called_once()

    def test_heartbeat(self):
        self.write(paused=1, pause_mask=2)
        self.assertGreaterEqual(drv.heartbeat(1)["elapsed_s"], 6.8)
        self.assertEqual(self.keys, ["space"])

    def test_module_mismatch(self):
        self.write(module="103PER")
        result = drv.navigate_to(target="ennemi", map_path=self.map_path)
        self.assertEqual(result["stop_reason"], "MODULE_CHANGED")
        self.assertIsNone(result["end_sector"])
        self.assertEqual(self.keys, [])

    def test_sector_navigation(self):
        self.write(paused=1, pause_mask=2)
        result = drv.navigate_to(target="B1", map_path=self.map_path)
        self.assertEqual(result["stop_reason"], "ARRIVED")
        self.assertEqual(result["end_sector"], "B1")
        self.assertEqual(self.keys, ["space", "w", "w"])

    def test_prepare_clone_and_extract(self):
        import prepare_save as saves
        from pykotor.resource.formats.erf import ERF, bytes_erf
        from pykotor.resource.formats.gff import GFF, GFFList, GFFStruct, bytes_gff, read_gff
        from pykotor.resource.type import ResourceType

        source = self.root / saves.PRESETS["avant-combat"]
        source.mkdir()
        target = self.root / saves.TARGET_SLOT_NAME
        nfo = GFF()
        nfo.root.set_string("LASTMODULE", "005EBO")
        nfo.root.set_string("SAVEGAMENAME", "avant-combat")
        (source / "savenfo.res").write_bytes(bytes_gff(nfo))
        (source / "PARTYTABLE.res").write_bytes(bytes_gff(GFF()))
        are, git, ifo = GFF(), GFF(), GFF()
        are.root.set_struct("Map", GFFStruct())
        fog = git.root.set_struct("AreaMap", GFFStruct())
        fog.set_uint32("AreaMapDataSize", 2)
        fog.set_binary("AreaMapData", b"\x00\x00")
        pc = ifo.root.set_list("Mod_PlayerList", GFFList()).add(0)
        pc.set_single("XPosition", 1.5)
        pc.set_single("YPosition", 2.5)
        creature = git.root.set_list("Creature List", GFFList()).add(0)
        creature.set_string("Tag", "Sith")
        creature.set_uint16("FactionID", 1)
        creature.set_int16("CurrentHitPoints", 80)
        creature.set_single("XPosition", 7.0)
        creature.set_single("YPosition", 2.5)
        module, save = ERF(), ERF()
        module.set_data("area", ResourceType.ARE, bytes_gff(are))
        module.set_data("area", ResourceType.GIT, bytes_gff(git))
        module.set_data("module", ResourceType.IFO, bytes_gff(ifo))
        save.set_data("005ebo", ResourceType.SAV, bytes_erf(module))
        (source / "SAVEGAME.sav").write_bytes(bytes_erf(save))
        original = {f.name: f.read_bytes() for f in source.iterdir()}
        with patch.multiple(saves, CLOUDSAVES_DIR=self.root, TARGET_DIR=target):
            with self.assertRaises(RuntimeError):
                saves._assert_safe_target(source)
            args = saves.build_parser().parse_args(["clone", "avant-combat", "--solo", "--teleport-to", "ennemi",
                                                     "--map-out", str(self.map_path)])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(saves.cmd_clone(args), 0)
            self.assertTrue(saves.inspect_save(target)["solo_mode"])
        self.assertEqual(original, {f.name: f.read_bytes() for f in source.iterdir()})
        mod = next(iter(saves.read_erf(target / "SAVEGAME.sav")))
        updated = next(r for r in saves.read_erf(mod.data) if r.restype == ResourceType.GIT)
        self.assertEqual(read_gff(updated.data).root.get_struct("AreaMap").get_binary("AreaMapData"), b"\xff\xff")
        amap = sector_map.AreaSectorMap.load(self.map_path)
        self.assertEqual(amap.resolve_target("ennemi")["tag"], "Sith")
        self.assertEqual(amap.pc_initial["x"], 5.0)
        self.assertEqual(amap.pc_initial["ox"], 1.0)

    def test_stop_after_turn(self):
        self.write(leader_ox_milli=0, leader_oy_milli=1000)
        def interrupt(key, **kwargs):
            self.press(key, **kwargs)
            self.write(combat=1)
        with patch.object(drv, "do_press", interrupt):
            result = drv.navigate_to(target="B1", map_path=self.map_path)
        self.assertEqual(result["stop_reason"], "COMBAT_OR_AUTOPAUSE")
        self.assertEqual(self.keys, ["d"])

    def test_change_during_motion(self):
        def transition(key, **kwargs):
            self.press(key, **kwargs)
            self.write(module="103PER")
        with patch.object(drv, "do_press", transition):
            result = drv.navigate_to(target="B1", map_path=self.map_path)
        self.assertEqual(result["stop_reason"], "MODULE_CHANGED")
        self.assertEqual(self.keys, ["w"])

    def test_no_false_success_without_motion(self):
        gs = drv.read_game_state()
        with self.assertRaisesRegex(RuntimeError, "déplacement"):
            live.check_motion(gs, {"game_state": gs, "stop_reason": "COMBAT_OR_AUTOPAUSE",
                                   "end_sector": "A1"}, self.map)

    def test_live_runner_simulation(self):
        drv.COMBAT_LOG.touch()
        drv.FEEDBACK_LOG.touch()
        out = self.root / "run"
        window = {"pid": 42, "width": 1280, "height": 720}
        def status(remote):
            return None if "esc" in self.keys else window
        def clone(command, **kwargs):
            self.map.save(Path(command[-1]))
        with (patch.object(live.subprocess, "run", side_effect=clone) as prepare,
              patch.object(live, "launch", return_value=42),
              patch.object(live, "window", status), patch.object(live, "time", drv.time),
              patch.object(drv, "do_click") as click, patch.object(drv, "do_capture", return_value=Image.new("RGB", (1280, 720))),
              contextlib.redirect_stdout(io.StringIO())):
            self.assertTrue(live.run_live(None, out), (out / "rapport.json").read_text("utf-8"))
        self.assertEqual(prepare.call_args.args[0][-5:-2], ["clone", "avant-combat", "--solo"])
        report = json.loads((out / "rapport.json").read_text("utf-8"))
        self.assertEqual(report["verdict"], "PASS")
        self.assertEqual(report["fermeture"], "fenêtre fermée")
        self.assertEqual(click.call_args_list[0].args, (770, 365))
        self.assertEqual(click.call_args_list[-1].args, (770, 505))
        self.assertEqual(report["distance_m"], 4)
        self.assertEqual(len(list(out.glob("*.png"))), 4)

    def test_live_runner_stops_before_click_in_wrong_resolution(self):
        out = self.root / "badwindow"
        with (patch.object(live.subprocess, "run"), patch.object(live, "launch", return_value=42),
              patch.object(live, "window", return_value={"pid": 42, "width": 1600, "height": 900}),
              patch.object(live, "time", drv.time), patch.object(sector_map.AreaSectorMap, "load", return_value=self.map),
              patch.object(drv, "do_click") as click, contextlib.redirect_stdout(io.StringIO())):
            self.assertFalse(live.run_live(None, out))
        self.assertIn("1600x900", (out / "rapport.json").read_text("utf-8"))
        click.assert_not_called()
        self.assertFalse(self.keys)

    def test_log_cursors_and_combat(self):
        drv.COMBAT_LOG.write_bytes(b"avant\r\n")
        self.write(combat=1)
        result = drv.run_combat_rounds(rounds=2, step_duration=0.4)
        self.assertEqual(result["feedback_log_diff"].splitlines(), ["Critique confirmé."] * 2)
        self.assertEqual(result["combat_log_diff"], "")
        drv.COMBAT_LOG.write_bytes(b"abc\r\n")
        self.assertEqual(drv.log_diff(advance=False), "abc\r\n")
        self.assertEqual(drv.log_diff(), "abc\r\n")
        self.assertEqual(drv.log_diff(), "")

    def test_vision_then_text_with_feedback(self):
        self.write(combat=1)
        images = [Image.new("RGB", (1024, 768), color) for color in ("black", "white")]
        def reply(*args, **kwargs):
            drv.COMBAT_LOG.write_bytes(b"Attaque\r\n")
            return {"content": '{"action":"press","args":{"key":"1"}}'}
        http = Mock()
        http.get.return_value.json.return_value = {"model": "modele-test"}
        http.post.return_value.json.return_value = {"choices": [{"message": {
            "content": '{"action":"done","args":{"status":"PASS","summary":"ok"}}'
        }}]}
        with (patch.object(drv, "do_capture", side_effect=images),
              patch.object(player.basalt_vision, "ask_vision", side_effect=reply) as vision,
              patch.object(player.basalt_vision, "requests", http), patch.object(player, "requests", http),
              patch.object(player, "time", drv.time), contextlib.redirect_stdout(io.StringIO())):
            drv.time.perf_counter.side_effect = drv.time.monotonic.side_effect
            result = player.run_autonomous_loop(
                goal="Test", max_steps=2, out_dir=self.root, driver_url="local", basalt_url="local",
                effort="low", max_width=512, max_tokens=420, grid=False, map_path=self.map_path,
                always_vision=False,
            )
        self.assertEqual([s["mode"] for s in result["steps"]], ["VISION", "TEXT"])
        payload = http.post.call_args.kwargs["json"]
        self.assertEqual(payload["model"], "modele-test")
        self.assertEqual(payload["messages"][0]["content"], vision.call_args.kwargs["system_prompt"])
        self.assertIn("Critique confirmé.", payload["messages"][1]["content"])
        self.assertEqual(json.loads((self.root / "run_log.json").read_text("utf-8"))["status"], "PASS")

    def test_unicorn_to_driver(self):
        if ORIGINAL is None:
            self.skipTest("Fournir --exe <swkotor2.exe.orig> pour tester le producteur x86")
        with patch.object(sys, "path", [str(HERE.parents[1] / "Patch-Binaire/content"), *sys.path]):
            import emu_telemetry_test as emu
        h = emu.TelemetryHarness(ORIGINAL, self.root, [*emu.K.COMBAT_LOG_ALL_IDS, "telemetry_dev"])
        self.addCleanup(h.close_all)
        print("SHA-256 en mémoire", emu.K.sha256_bytes(h.pe.data))
        h.run_startup()
        h.tick = self.ms
        h.call_frame(0)
        self.assertEqual(drv.read_game_state()["screen"], "menu_or_loading")
        drv.mark_all_logs()
        h.call_feedback("Restauré", ret_addr=emu.T.VA_LOAD_FEEDBACK_RET)
        h.call_feedback("Critique confirmé", ret_addr=0x0082E0AB)
        self.assertEqual(drv.fblog_diff().splitlines(), ["[19:30:45] Critique confirmé"])
        world = emu.build_fake_world(h)
        self.ms += 200
        h.tick = self.ms
        h.call_frame(world)
        gs = drv.read_game_state()
        self.assertTrue(gs["fresh"])
        self.assertEqual(len(gs["raw"]), 26)
        self.assertEqual((gs["x"], gs["y"], gs["yaw_deg"]), (-12.345, 45.678, 135))
        self.assertIn("Droïde assassin (hostile)", drv.format_game_state_digest(gs))
        self.assertEqual(drv.control_issue(gs), "ENGINE_PAUSE")
        h.mock_target_va = 0
        self.ms += 200
        h.tick = self.ms
        h.call_frame(world)
        self.assertFalse(drv.read_game_state()["target_valid"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--exe", type=Path)
    args, rest = parser.parse_known_args()
    ORIGINAL = args.exe
    unittest.main(argv=[sys.argv[0], *rest])
