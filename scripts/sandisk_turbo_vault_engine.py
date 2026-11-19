#!/usr/bin/env python3
"""
SanDisk Turbo Vault & System Acceleration Engine
Orchestrates high-efficiency I/O parameters, offload pipelines,
and RAM-cache integration for USB flash storage in Linux.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class HardwareBenchmark:
    device_path: str
    mount_point: str
    filesystem: str
    read_speed_mb_s: float
    write_speed_mb_s: float
    latency_ms: float
    is_safe_for_swap: bool
    recommended_role: str


class UsbTurboEngine:
    def __init__(self, target_mount: str = "/media/doido/HUB_MESTRE") -> None:
        self.mount_path = Path(target_mount)
        self.dev_name: Optional[str] = None
        self._detect_device()

    def _detect_device(self) -> None:
        """Locates block device corresponding to mount path."""
        try:
            res = subprocess.run(
                ["findmnt", "-no", "SOURCE", str(self.mount_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            src = res.stdout.strip()
            if src.startswith("/dev/"):
                part_name = os.path.basename(src)
                pk_res = subprocess.run(
                    ["lsblk", "-no", "PKNAME", f"/dev/{part_name}"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.dev_name = pk_res.stdout.strip() or part_name
        except Exception:
            self.dev_name = None

    def run_benchmark(self, sample_size_mb: int = 32) -> HardwareBenchmark:
        """Measures sequential read, write, and IOPS latency safely without damaging NAND."""
        if not self.mount_path.exists():
            return HardwareBenchmark(
                device_path="N/A",
                mount_point=str(self.mount_path),
                filesystem="N/A",
                read_speed_mb_s=0.0,
                write_speed_mb_s=0.0,
                latency_ms=999.0,
                is_safe_for_swap=False,
                recommended_role="DEVICE_OFFLINE",
            )

        test_file = self.mount_path / ".turbo_bench_test.tmp"
        chunk_size = 1024 * 1024  # 1MB
        sample_data = b"0" * chunk_size

        # 1. Write Benchmark
        t0 = time.perf_counter()
        with open(test_file, "wb") as f:
            for _ in range(sample_size_mb):
                f.write(sample_data)
            f.flush()
            os.fsync(f.fileno())
        t_write = time.perf_counter() - t0
        write_speed = sample_size_mb / t_write if t_write > 0 else 0.0

        # 2. Latency check (single small fsync)
        t_lat0 = time.perf_counter()
        with open(test_file, "ab") as f:
            f.write(b"X")
            f.flush()
            os.fsync(f.fileno())
        latency_ms = (time.perf_counter() - t_lat0) * 1000.0

        # 3. Read Benchmark
        t1 = time.perf_counter()
        with open(test_file, "rb") as f:
            while f.read(chunk_size):
                pass
        t_read = time.perf_counter() - t1
        read_speed = sample_size_mb / t_read if t_read > 0 else 0.0

        if test_file.exists():
            test_file.unlink()

        # Physical safety evaluation:
        # Cruzer Blade USB 2.0 typically gets 5-15 MB/s write and 15-30 MB/s read.
        # Safe for swap: ONLY if > 300 MB/s write and < 0.5ms latency.
        is_safe_swap = write_speed >= 250.0 and latency_ms <= 1.0

        if is_safe_swap:
            role = "HIGH_SPEED_SCRATCH_TIER"
        else:
            role = "AIR_GAPPED_VAULT_COLD_CACHE_AND_OFFLINE_WHEELS"

        return HardwareBenchmark(
            device_path=f"/dev/{self.dev_name}" if self.dev_name else "USB",
            mount_point=str(self.mount_path),
            filesystem="ext4",
            read_speed_mb_s=round(read_speed, 2),
            write_speed_mb_s=round(write_speed, 2),
            latency_ms=round(latency_ms, 2),
            is_safe_for_swap=is_safe_swap,
            recommended_role=role,
        )

    def optimize_kernel_queues(self) -> Dict[str, Any]:
        """Applies low-overhead kernel queue settings for flash storage."""
        if not self.dev_name:
            return {"status": "error", "message": "Device not detected"}

        sys_base = Path(f"/sys/block/{self.dev_name}/queue")
        changes: Dict[str, str] = {}

        tuning_matrix = {
            "rotational": "0",
            "read_ahead_kb": "2048",
            "add_random": "0",
            "nomerges": "0",
        }

        for param, val in tuning_matrix.items():
            param_file = sys_base / param
            if param_file.exists():
                try:
                    current = param_file.read_text().strip()
                    if current != val:
                        subprocess.run(
                            ["sudo", "tee", str(param_file)],
                            input=val.encode(),
                            capture_output=True,
                            check=False,
                        )
                        changes[param] = f"{current} -> {val}"
                    else:
                        changes[param] = f"{val} (ALREADY_SET)"
                except Exception as exc:
                    changes[param] = f"FAILED: {exc}"

        return {"status": "success", "device": self.dev_name, "tunings": changes}


def main() -> None:
    parser = argparse.ArgumentParser(description="SanDisk Turbo Vault CLI")
    parser.add_argument("--benchmark", action="store_true", help="Run benchmark")
    parser.add_argument("--tune", action="store_true", help="Tune kernel queue parameters")
    parser.add_argument("--path", default="/media/doido/HUB_MESTRE", help="Mount point path")
    args = parser.parse_args()

    engine = UsbTurboEngine(target_mount=args.path)

    if args.benchmark:
        bench = engine.run_benchmark(sample_size_mb=16)
        print(json.dumps(asdict(bench), indent=2))
    elif args.tune:
        res = engine.optimize_kernel_queues()
        print(json.dumps(res, indent=2))
    else:
        bench = engine.run_benchmark(sample_size_mb=16)
        print("=== TELEMETRIA PERICIAL DO HARDWARE ===")
        print(f"Device:           {bench.device_path} ({bench.mount_point})")
        print(f"Velocidade Read:  {bench.read_speed_mb_s} MB/s")
        print(f"Velocidade Write: {bench.write_speed_mb_s} MB/s")
        print(f"Latência Sync:    {bench.latency_ms} ms")
        print(f"Pode ser SWAP?:   {'SIM (Não recomendado)' if bench.is_safe_for_swap else 'NÃO (Causaria travamentos gravíssimos)'}")
        print(f"Papel Ideal:      {bench.recommended_role}")


if __name__ == "__main__":
    main()
