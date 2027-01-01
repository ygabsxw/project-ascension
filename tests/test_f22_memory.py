"""Testes dos argumentos e dos formatos de log JVM 21 usados na Fase 22."""
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import f22_memory as mem


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

    def file(self, name, contents, encoding="utf-8"):
        path = Path(self.temp.name) / name
        path.write_text(contents, encoding=encoding)
        return path

    def test_opt_in_flags_and_heap(self):
        mac = mem.jvm_options("mac-m5-16", "g1", launcher=True)
        self.assertEqual(mac["xmx_mib"], 8704)
        self.assertEqual(mac["xms_mib"], 2048)
        self.assertIn("-XX:+UseG1GC", mac["flags"])
        reserve = mem.jvm_options("mac-m5-16", "g1-reserva-20", launcher=True)
        self.assertEqual(reserve["xmx_mib"], mac["xmx_mib"])
        self.assertEqual(set(reserve["flags"]) - set(mac["flags"]), {"-XX:G1ReservePercent=20"})
        self.assertNotIn("-XX:G1ReservePercent=20", mac["flags"])
        self.assertFalse(any(flag.startswith(("-Xm", "-Xlog", "-XX:MinHeap")) for flag in mac["flags"]))
        server = mem.jvm_options("servidor-2", "g1-10-30", 7, recording="gc")["flags"]
        self.assertIn("-Xmx7168m", server)
        self.assertIn("-XX:MinHeapFreeRatio=10", server)
        self.assertIn(mem.GC_LOG, server)
        self.assertNotIn("-XX:+UseStringDeduplication", server)
        zgc = mem.jvm_options("desktop-5060-32", "zgc-geracional", recording="diagnostico")["flags"]
        self.assertIn("-XX:+ZGenerational", zgc)
        self.assertNotIn("-XX:+UseG1GC", zgc)
        self.assertIn("-XX:NativeMemoryTracking=summary", zgc)

    def test_gc_count_ignores_start_and_concurrent_and_keeps_units_separate(self):
        part1 = self.file("gc.log.0", """[0.200s][info][gc,start    ] GC(0) Pause Young (Normal) (G1 Evacuation Pause)
[0.201s][info][gc,phases   ] GC(0)   Evacuate Collection Set: 1.0ms
[0.203s][info][gc,metaspace] GC(0) Metaspace: 500K(600K)->512K(640K) NonClass: 100K(140K)->100K(140K)
[0.203s][info][gc          ] GC(0) Pause Young (Normal) (G1 Evacuation Pause) 128M->2M(2048M) 2.345ms
[0.203s][info][safepoint   ] Safepoint "G1CollectForAllocation", Total: 3000000 ns
[0.301s][info][gc          ] GC(1) Concurrent Mark Cycle 123.125ms
""")
        part2 = self.file("gc.log", """[2.000s][info][gc          ] GC(2) Pause Full (G1 Compaction Pause) 7789M->5530M(8704M) 30.765ms
[3.000s][info][gc          ] GC(3) Pause Remark 3000M->2400M(8400M) 1.123ms
""")
        result = mem.gc_summary([part1, part2], since=.2, until=3)
        self.assertEqual(result["gc_pause_ms"]["n"], 2)
        self.assertAlmostEqual(result["gc_pause_ms"]["total"], 33.110)
        self.assertEqual(result["g1_full_gc"], 1)
        self.assertEqual(result["safepoint_total_ms"]["p99"], 3)
        self.assertEqual(result["g1_heap_post_pause_used_mib"]["max"], 5530)
        self.assertEqual(result["g1_heap_at_pause_committed_mib"]["max"], 8704)
        self.assertEqual(result["g1_metaspace_post_gc_used_mib"]["max"], .5)

    def test_generational_zgc_pause(self):
        log = self.file("zgc.log", """[2.000s][info][gc,phases   ] GC(0) Y: Pause Mark Start (Major) 0.007ms
[2.003s][info][gc,phases   ] GC(0) O: Pause Mark End 0.004ms
[2.009s][info][gc,phases   ] GC(0) Y: Concurrent Mark 1.402ms
[2.300s][info][gc          ] Allocation Stall (main) 4.250ms
[2.350s][info][gc          ] GC(0) Major Collection (Warmup) 38M(40%)->38M(40%) 350.122ms
""")
        result = mem.gc_summary([log])
        self.assertEqual(result["gc_pause_ms"]["p99"], .007)
        self.assertEqual(result["gc_pause_ms"]["n"], 2)
        self.assertEqual(result["zgc_allocation_stall_ms"]["p99"], 4.25)
        self.assertEqual(result["g1_heap_at_pause_committed_mib"]["n"], 0)

    def test_gc_window_with_uptime_millis(self):
        log = self.file("gc.log", "[1999ms][info][gc] GC(0) Pause Cleanup 3.100ms\n"
                                 "[2000ms][info][gc] GC(1) Pause Cleanup 5.100ms\n"
                                 "[2500ms][info][gc] GC(2) Pause Cleanup 7.100ms\n")
        result = mem.gc_summary([log], since=2, until=2.5)
        self.assertEqual(result["gc_pause_ms"]["n"], 1)
        self.assertEqual(result["gc_pause_ms"]["mean"], 5.1)

    def test_old_logs_without_uptime(self):
        log = self.file("gc.log", "[2026-12-30T23:21:30.685-0300][info][gc] GC(3) Pause Cleanup 0.993ms\n")
        self.assertEqual(mem.gc_summary([log])["gc_pause_ms"]["p99"], .993)
        with self.assertRaisesRegex(ValueError, "sem a coluna uptime"):
            mem.gc_summary([log], since=0)

    def test_game_boot_and_jei_parser(self):
        log = self.file("latest.log", """[Render thread/INFO] Starting JEI took 2.023 minutes
[Render thread/INFO] Starting JEI took 244.5 milliseconds
[Render thread/INFO] Starting JEI took 12 s
[main/INFO] Done (12.150s)! For help, type "help"
[server/INFO] Done (0.231s)! For help, type "help"
""")
        self.assertEqual(mem.game_log_summary(log), {
            "jei_starting_s": [121.38, .2445, 12], "server_done_internal_s": [12.15, .231],
        })

    def test_one_percent_low_uses_slowest_sample_mean(self):
        log = self.file("frames.csv", "frame_ms\n" + "10\n" * 149 + "40\n60\n")
        result = mem.frame_summary(log)
        self.assertEqual(result["one_percent_low_fps"], 20)
        self.assertTrue(math.isclose(result["mean_fps"], 94.969))
        self.assertEqual(result["frames_over_50ms"], 1)

    def test_presentmon_requires_pid_and_ignores_other_processes(self):
        log = self.file("frames.csv", """ProcessID,SwapChainAddress,MsBetweenPresents
13,0x4,0
13,0x4,24
13,0x4,16
7,0x3,999
""", encoding="utf-8-sig")
        with self.assertRaisesRegex(ValueError, "--frame-pid"):
            mem.frame_summary(log)
        self.assertEqual(mem.frame_summary(log, java_pid=13)["mean_fps"], 50)


if __name__ == "__main__":
    unittest.main()
