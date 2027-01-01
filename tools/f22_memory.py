#!/usr/bin/env python3
"""Gera argumentos JVM e coleta métricas da Fase 22 localmente, sem editar a instância."""
import argparse
import csv
import json
import math
import platform
import re
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


# MiB. Os controles de heap do launcher prevalecem na execução do cliente.
HEAP_MAX = {
    "mac-m5-16": 8704,
    "legion-4070-16": 8704,
    "desktop-1650s-16": 8704,
    "desktop-5060-32": 9216,
    "servidor-2": 8192,
    "servidor-4": 9216,
}
COLLECTORS = ("g1", "g1-10-30", "g1-reserva-20", "zgc-geracional")
GC_LOG = ("-Xlog:gc*,safepoint:file=f22-gc.log:time,uptime,level,tags"
          ":filecount=3,filesize=16M")
DIAGNOSTIC = (
    "-XX:NativeMemoryTracking=summary",
    "-XX:StartFlightRecording=filename=f22.jfr,settings=profile,maxage=30m,"
    "maxsize=256M,dumponexit=true",
)

UPTIME = re.compile(r"\[(\d+(?:\.\d+)?)(ms|s)\]")
TAGGED_GC = re.compile(
    r"\[(gc(?:,\w+)*)\s*\]\s+GC\(\d+\)\s+(?P<message>.+)$"
)
PAUSE = re.compile(r"^(?:[YO]: )?Pause .+?\s(\d+(?:\.\d+)?)(ns|us|ms|s)$")
ALLOCATION_STALL = re.compile(r"\[gc\s*\]\s+Allocation Stall \(.*\) (\d+(?:\.\d+)?)ms$")
G1_HEAP = re.compile(r"\b(\d+)([BKMG])->(\d+)([BKMG])\((\d+)([BKMG])\)")
G1_METASPACE = re.compile(r"^Metaspace:\s+(\d+)([BKMG])\(\d+[BKMG]\)->"
                          r"(\d+)([BKMG])\((\d+)([BKMG])\)")
SAFEPOINT = re.compile(
    r'\[safepoint\s*\].*?Total:\s*(\d+(?:\.\d+)?)\s*(ns|us|ms|s)'
)
JEI_LOAD = re.compile(r"Starting JEI took ([\d.]+) (ms|s|milliseconds?|seconds?|minutes?)\b")
SERVER_LOAD = re.compile(r'Done \(([\d.]+)s\)! For help, type "help"')
MIB_BY_UNIT = {"B": 1 / 1024**2, "K": 1 / 1024, "M": 1, "G": 1024}
MS_BY_UNIT = {"ns": 1e-6, "us": 1e-3, "ms": 1, "s": 1000}
S_BY_UNIT = {"ms": .001, "millisecond": .001, "s": 1, "second": 1, "minute": 60}


def jvm_options(profile, collector, heap_gib=None, *, launcher=False, recording="off"):
    if profile not in HEAP_MAX:
        raise ValueError("Perfil de memória desconhecido")
    if collector not in COLLECTORS:
        raise ValueError("Coletor desconhecido")
    if heap_gib is not None and heap_gib not in {6, 7, 8, 9}:
        raise ValueError("Use 6, 7, 8 ou 9 GiB no ensaio")
    if recording not in {"off", "gc", "diagnostico"}:
        raise ValueError("Nível de medição desconhecido")

    xmx = HEAP_MAX[profile] if heap_gib is None else heap_gib * 1024
    flags = [] if launcher else ["-Xms2048m", f"-Xmx{xmx}m"]
    if collector == "zgc-geracional":
        flags += ["-XX:+UseZGC", "-XX:+ZGenerational"]
    else:
        flags += ["-XX:+UseG1GC"]
        if collector == "g1-10-30":
            flags += ["-XX:MinHeapFreeRatio=10", "-XX:MaxHeapFreeRatio=30"]
        elif collector == "g1-reserva-20":
            flags += ["-XX:G1ReservePercent=20"]
    # Flags mantidas idênticas no A/B do mesmo alvo. O dedicado parte de 2/8 GiB.
    if not profile.startswith("servidor"):
        flags += ["-XX:+UseStringDeduplication", "-XX:ReservedCodeCacheSize=400M"]
    if recording != "off":
        flags.append(GC_LOG)
    if recording == "diagnostico":
        flags.extend(DIAGNOSTIC)
    return {"xms_mib": 2048, "xmx_mib": xmx, "flags": flags}


def percentile(sorted_values, fraction):
    return sorted_values[max(0, math.ceil(fraction * len(sorted_values)) - 1)]


def stats(values, *, with_total=False):
    if not values:
        return {"n": 0}
    ordered = sorted(values)
    summary = {
        "n": len(ordered),
        "mean": round(statistics.fmean(ordered), 3),
        "p50": round(percentile(ordered, .50), 3),
        "p95": round(percentile(ordered, .95), 3),
        "p99": round(percentile(ordered, .99), 3),
        "max": round(ordered[-1], 3),
    }
    if with_total:
        summary["total"] = round(sum(ordered), 3)
    return summary


def gc_summary(paths, since=None, until=None):
    pauses, safepoints, allocation_stalls, heap, metaspace = [], [], [], [], []
    full = 0
    for path in paths:
        with path.open(encoding="utf-8", errors="replace") as log:
            for line in log:
                match = TAGGED_GC.search(line)
                safepoint = SAFEPOINT.search(line)
                stall = ALLOCATION_STALL.search(line)
                if not (match or safepoint or stall):
                    continue
                if since is not None or until is not None:
                    uptime = UPTIME.search(line)
                    if not uptime:
                        raise ValueError(f"{path} sem a coluna uptime. Analise o arquivo inteiro.")
                    seconds = float(uptime[1]) / (1000 if uptime[2] == "ms" else 1)
                    if ((since is not None and seconds < since)
                            or (until is not None and seconds >= until)):
                        continue
                if stall:
                    allocation_stalls.append(float(stall[1]))
                if safepoint:
                    safepoints.append(float(safepoint[1]) * MS_BY_UNIT[safepoint[2]])
                if not match:
                    continue
                tags, message = match.groups()
                if tags in {"gc", "gc,phases"} and (pause := PAUSE.match(message)):
                    pauses.append(float(pause[1]) * MS_BY_UNIT[pause[2]])
                    if tags == "gc" and message.startswith("Pause Full "):
                        full += 1
                    if tags == "gc" and (usage := G1_HEAP.search(message)):
                        heap.append([int(usage[3]) * MIB_BY_UNIT[usage[4]],
                                     int(usage[5]) * MIB_BY_UNIT[usage[6]]])
                if tags == "gc,metaspace" and (usage := G1_METASPACE.match(message)):
                    metaspace.append([int(usage[3]) * MIB_BY_UNIT[usage[4]],
                                      int(usage[5]) * MIB_BY_UNIT[usage[6]]])
    return {
        "gc_pause_ms": stats(pauses, with_total=True),
        "g1_full_gc": full,
        "zgc_allocation_stall_ms": stats(allocation_stalls, with_total=True),
        "safepoint_total_ms": stats(safepoints, with_total=True),
        "g1_heap_post_pause_used_mib": stats([row[0] for row in heap]),
        "g1_heap_at_pause_committed_mib": stats([row[1] for row in heap]),
        "g1_metaspace_post_gc_used_mib": stats([row[0] for row in metaspace]),
        "g1_metaspace_at_gc_committed_mib": stats([row[1] for row in metaspace]),
    }


def game_log_summary(path):
    jei, boot = [], []
    with path.open(encoding="utf-8", errors="replace") as log:
        for line in log:
            if match := JEI_LOAD.search(line):
                unit = match[2] if match[2] in S_BY_UNIT else match[2].removesuffix("s")
                jei.append(round(float(match[1]) * S_BY_UNIT[unit], 6))
            if match := SERVER_LOAD.search(line):
                boot.append(float(match[1]))
    return {"jei_starting_s": jei, "server_done_internal_s": boot}


def frame_summary(path, java_pid=None):
    frames, swap_chains = [], set()
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        fields = reader.fieldnames or []
        if "frame_ms" in fields:
            column = "frame_ms"
        elif "MsBetweenPresents" in fields:
            column = "MsBetweenPresents"
            if "ProcessID" in fields and java_pid is None:
                raise ValueError("Use --frame-pid com o PID Java no CSV do PresentMon.")
        else:
            raise ValueError("CSV precisa da coluna frame_ms ou MsBetweenPresents")
        for row in reader:
            if java_pid is not None and "ProcessID" in fields and row["ProcessID"] != str(java_pid):
                continue
            if column == "MsBetweenPresents" and row[column] in ("", "0", "0.0", "NA"):
                continue  # Primeira amostra ou intervalo ausente no PresentMon.
            try:
                value = float(row[column])
            except (ValueError, TypeError) as error:
                raise ValueError(f"Frame inválido na linha {reader.line_num}") from error
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"Frame inválido na linha {reader.line_num}")
            frames.append(value)
            if address := row.get("SwapChainAddress"):
                swap_chains.add(address)
    if len(swap_chains) > 1:
        raise ValueError("Filtre o CSV para uma única cadeia de apresentação (SwapChainAddress).")
    if not frames:
        raise ValueError("CSV sem frames para o filtro selecionado")
    slowest = sorted(frames, reverse=True)[:math.ceil(.01 * len(frames))]
    return {
        "frame_ms": stats(frames),
        "mean_fps": round(1000 / statistics.fmean(frames), 3),
        "one_percent_low_fps": round(1000 / statistics.fmean(slowest), 3),
        "frames_over_50ms": sum(value > 50 for value in frames),
    }


def command(*args):
    result = subprocess.run(args, capture_output=True, text=True, timeout=30, check=True)
    return result.stdout.strip()


def darwin_process_footprint(pid):
    import ctypes

    # RUSAGE_INFO_V0 as declared in the macOS SDK (sys/resource.h).
    class RusageInfoV0(ctypes.Structure):
        _fields_ = [
            ("uuid", ctypes.c_uint8 * 16),
            ("user_time", ctypes.c_uint64),
            ("system_time", ctypes.c_uint64),
            ("package_idle_wakeups", ctypes.c_uint64),
            ("interrupt_wakeups", ctypes.c_uint64),
            ("pageins", ctypes.c_uint64),
            ("wired_size", ctypes.c_uint64),
            ("resident_size", ctypes.c_uint64),
            ("physical_footprint", ctypes.c_uint64),
            ("process_start_abstime", ctypes.c_uint64),
            ("process_exit_abstime", ctypes.c_uint64),
        ]

    try:
        libproc = ctypes.CDLL("/usr/lib/libproc.dylib")
        query = libproc.proc_pid_rusage
    except (OSError, AttributeError):
        return {}
    query.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    query.restype = ctypes.c_int
    usage = RusageInfoV0()
    if query(pid, 0, ctypes.byref(usage)) != 0:
        return {}
    return {
        "physical_footprint_kib": usage.physical_footprint // 1024,
        "pageins": usage.pageins,
    }


def process_memory(pid, system):
    if system == "Darwin":
        return {
            "rss_kib": int(command("ps", "-o", "rss=", "-p", str(pid))),
            "swap_system_raw": command("sysctl", "-n", "vm.swapusage"),
            **darwin_process_footprint(pid),
        }
    if system == "Linux":
        status = Path(f"/proc/{pid}/status").read_text()
        meminfo = Path("/proc/meminfo").read_text()
        keys = re.findall(r"^(VmRSS|VmSwap|MemAvailable|SwapTotal|SwapFree):\s+(\d+) kB$", status + meminfo, re.M)
        return {key + "_kib": int(value) for key, value in keys}
    if system == "Windows":
        expression = (
            f"$p = Get-Process -Id {pid} -ErrorAction Stop; "
            "$os = Get-CimInstance Win32_OperatingSystem -ErrorAction Stop; "
            "$swap = Get-CimInstance Win32_PageFileUsage -ErrorAction Stop; "
            "@{ working_set_bytes = $p.WorkingSet64; private_bytes = $p.PrivateMemorySize64; "
            "free_physical_system_kib = $os.FreePhysicalMemory; "
            "pagefile_used_system_mib = ($swap | Measure-Object CurrentUsage -Sum).Sum } "
            "| ConvertTo-Json -Compress"
        )
        return json.loads(command("powershell.exe", "-NoProfile", "-NonInteractive", "-Command", expression))
    raise ValueError(f"Sistema sem coletor de processo: {system}")


def snapshot(pid, jcmd=None):
    system = platform.system()
    result = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "platform": system,
        "arch": platform.machine(),
        "pid": pid,
        "os_memory": process_memory(pid, system),
    }
    if jcmd:
        result["java"] = {}
        for name, options in (
            ("uptime", ["VM.uptime"]),
            ("heap", ["GC.heap_info"]),
            ("nmt", ["VM.native_memory", "summary", "scale=MB"]),
        ):
            result["java"][name] = command(jcmd, str(pid), *options)
    return result


def positive_pid(value):
    pid = int(value)
    if pid <= 0:
        raise argparse.ArgumentTypeError("Use um PID inteiro positivo")
    return pid


def nonnegative_seconds(value):
    sec = float(value)
    if not math.isfinite(sec) or sec < 0:
        raise argparse.ArgumentTypeError("Use um número finito de segundos a partir de zero")
    return sec


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    args_cli = actions.add_parser("args", help="Imprime argumentos para Java 21")
    args_cli.add_argument("profile", choices=HEAP_MAX)
    args_cli.add_argument("--collector", choices=COLLECTORS, default="g1")
    args_cli.add_argument("--heap-gib", type=int, choices=(6, 7, 8, 9))
    args_cli.add_argument("--recording", choices=("off", "gc", "diagnostico"), default="off")
    args_cli.add_argument("--launcher", action="store_true", help="Omite -Xms/-Xmx")
    args_cli.add_argument("--json", action="store_true", help="Inclui os valores de heap em MiB")
    snap_cli = actions.add_parser("snapshot", help="Lê memória do SO e, opcionalmente, da JVM")
    snap_cli.add_argument("pid", type=positive_pid)
    snap_cli.add_argument("--jcmd", help="Caminho do jcmd do JDK 21 ou nome no PATH")
    summary_cli = actions.add_parser("summary", help="Resume GC, JEI, arranque interno e frames")
    summary_cli.add_argument("--gc", type=Path, nargs="+", help="Partes do log GC de uma única rodada")
    summary_cli.add_argument("--since", type=nonnegative_seconds, help="Uptime inicial inclusivo em segundos")
    summary_cli.add_argument("--until", type=nonnegative_seconds, help="Uptime final exclusivo em segundos")
    summary_cli.add_argument("--game-log", type=Path)
    summary_cli.add_argument("--frames", type=Path)
    summary_cli.add_argument("--frame-pid", type=positive_pid)
    args = parser.parse_args()

    try:
        if args.action == "args":
            data = jvm_options(args.profile, args.collector, args.heap_gib,
                               launcher=args.launcher, recording=args.recording)
            print(json.dumps(data, ensure_ascii=False) if args.json else " ".join(data["flags"]))
            return
        if args.action == "snapshot":
            result = snapshot(args.pid, args.jcmd)
        else:
            if not (args.gc or args.game_log or args.frames):
                parser.error("Indique pelo menos --gc, --game-log ou --frames")
            if (args.since is not None or args.until is not None) and not args.gc:
                parser.error("--since e --until filtram somente --gc")
            if args.since is not None and args.until is not None and args.since >= args.until:
                parser.error("--until deve ser maior que --since")
            if args.frame_pid is not None and not args.frames:
                parser.error("--frame-pid requer --frames")
            result = {}
            if args.gc:
                result["gc"] = gc_summary(args.gc, args.since, args.until)
            if args.game_log:
                result["game_log"] = game_log_summary(args.game_log)
            if args.frames:
                result["frames"] = frame_summary(args.frames, args.frame_pid)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Falha na medição: {error}\n")


if __name__ == "__main__":
    main()
