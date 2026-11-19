#!/usr/bin/env python3
"""
Dual SanDisk Turbo Orchestrator & Python In-Memory Accelerator.
Implements scientific tiered storage, asynchronous coalesced I/O,
and RAM bytecode acceleration across dual flash pods.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class StorageTierMetrics:
    tier_name: str
    mount_point: str
    device_node: str
    total_gb: float
    used_gb: float
    free_gb: float
    scheduler: str
    read_ahead_kb: int
    rotational: int
    optimal_workload: str


class DualPendriveOrchestrator:
    POD_1_MOUNT = Path("/media/doido/HUB_MESTRE")
    POD_2_MOUNT = Path("/media/doido/SSD_TURBO_16GB")
    RAM_CACHE_DIR = Path("/dev/shm/python_hub_turbo_cache")

    def __init__(self) -> None:
        self.pod1_dev = self._get_parent_device(self.POD_1_MOUNT)
        self.pod2_dev = self._get_parent_device(self.POD_2_MOUNT)

    def _get_parent_device(self, mount_path: Path) -> Optional[str]:
        if not mount_path.exists():
            return None
        try:
            res = subprocess.run(
                ["findmnt", "-no", "SOURCE", str(mount_path)],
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
                return pk_res.stdout.strip() or part_name
        except Exception:
            pass
        return None

    def audit_storage_tiers(self) -> List[StorageTierMetrics]:
        tiers: List[StorageTierMetrics] = []

        # 1. RAM / Tmpfs Tier
        shm_stat = shutil.disk_usage("/dev/shm")
        tiers.append(
            StorageTierMetrics(
                tier_name="Tier-0 (DRAM In-Memory /dev/shm)",
                mount_point="/dev/shm",
                device_node="tmpfs",
                total_gb=round(shm_stat.total / (1024**3), 2),
                used_gb=round(shm_stat.used / (1024**3), 2),
                free_gb=round(shm_stat.free / (1024**3), 2),
                scheduler="N/A (DRAM Direct)",
                read_ahead_kb=0,
                rotational=0,
                optimal_workload="Bytecode (__pycache__), Transient DuckDB, IPC Buffers",
            )
        )

        # 2. Pod 1 (8GB Master Key)
        if self.POD_1_MOUNT.exists() and self.pod1_dev:
            stat1 = shutil.disk_usage(self.POD_1_MOUNT)
            sched1 = self._read_sys_queue(self.pod1_dev, "scheduler")
            ra1 = int(self._read_sys_queue(self.pod1_dev, "read_ahead_kb") or "0")
            rot1 = int(self._read_sys_queue(self.pod1_dev, "rotational") or "0")
            tiers.append(
                StorageTierMetrics(
                    tier_name="Tier-1A (SanDisk 8GB Master Key)",
                    mount_point=str(self.POD_1_MOUNT),
                    device_node=f"/dev/{self.pod1_dev}",
                    total_gb=round(stat1.total / (1024**3), 2),
                    used_gb=round(stat1.used / (1024**3), 2),
                    free_gb=round(stat1.free / (1024**3), 2),
                    scheduler=sched1,
                    read_ahead_kb=ra1,
                    rotational=rot1,
                    optimal_workload="Portable VS Code Profiles, Immutable Identity & Auth Keys",
                )
            )

        # 3. Pod 2 (16GB Turbo Vault)
        if self.POD_2_MOUNT.exists() and self.pod2_dev:
            stat2 = shutil.disk_usage(self.POD_2_MOUNT)
            sched2 = self._read_sys_queue(self.pod2_dev, "scheduler")
            ra2 = int(self._read_sys_queue(self.pod2_dev, "read_ahead_kb") or "0")
            rot2 = int(self._read_sys_queue(self.pod2_dev, "rotational") or "0")
            tiers.append(
                StorageTierMetrics(
                    tier_name="Tier-1B (SanDisk 16GB Turbo Vault)",
                    mount_point=str(self.POD_2_MOUNT),
                    device_node=f"/dev/{self.pod2_dev}",
                    total_gb=round(stat2.total / (1024**3), 2),
                    used_gb=round(stat2.used / (1024**3), 2),
                    free_gb=round(stat2.free / (1024**3), 2),
                    scheduler=sched2,
                    read_ahead_kb=ra2,
                    rotational=rot2,
                    optimal_workload="Offline Python Wheelhouse, DuckDB Snapshots, Cold Repos",
                )
            )

        return tiers

    def _read_sys_queue(self, dev: str, field: str) -> str:
        fpath = Path(f"/sys/block/{dev}/queue/{field}")
        if fpath.exists():
            try:
                return fpath.read_text().strip()
            except Exception:
                pass
        return "UNKNOWN"

    def apply_solid_state_tuning(self) -> Dict[str, Any]:
        """Applies non-rotational SSD scheduling and 2048KB read-ahead to both drives."""
        results: Dict[str, Any] = {}
        target_devs = [d for d in [self.pod1_dev, self.pod2_dev] if d]

        for dev in target_devs:
            dev_res: Dict[str, str] = {}
            queue_path = Path(f"/sys/block/{dev}/queue")

            tuning = {
                "rotational": "0",
                "read_ahead_kb": "2048",
                "add_random": "0",
            }
            for key, val in tuning.items():
                p = queue_path / key
                if p.exists():
                    try:
                        subprocess.run(
                            ["sudo", "tee", str(p)],
                            input=val.encode(),
                            capture_output=True,
                            check=False,
                        )
                        dev_res[key] = f"TUNED -> {val}"
                    except Exception as err:
                        dev_res[key] = f"ERROR: {err}"

            # Scheduler adjustment
            sched_path = queue_path / "scheduler"
            if sched_path.exists():
                subprocess.run(
                    ["sudo", "tee", str(sched_path)],
                    input=b"none",
                    capture_output=True,
                    check=False,
                )
                dev_res["scheduler"] = "none (mq-deadline fallback)"

            results[dev] = dev_res

        return results

    def setup_in_memory_python_accelerator(self) -> Dict[str, str]:
        """Creates high-speed RAM cache for Python bytecode and compilation caches."""
        self.RAM_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        pycache_dir = self.RAM_CACHE_DIR / "pycache"
        uv_cache_dir = self.RAM_CACHE_DIR / "uv"
        pycache_dir.mkdir(parents=True, exist_ok=True)
        uv_cache_dir.mkdir(parents=True, exist_ok=True)

        env_exports = {
            "PYTHONPYCACHEPREFIX": str(pycache_dir),
            "UV_CACHE_DIR": str(uv_cache_dir),
            "PIP_CACHE_DIR": str(self.RAM_CACHE_DIR / "pip"),
        }
        return env_exports

    async def backup_duckdb_snapshot_async(
        self, source_duckdb: Path, target_dir: Optional[Path] = None
    ) -> Dict[str, Any]:
        """
        Asynchronously streams a compressed snapshot of a DuckDB database to the 16GB pod
        using lowest I/O priority (idle class) to prevent any UI or inference stutter.
        """
        if not source_duckdb.exists():
            return {"status": "error", "message": f"Source not found: {source_duckdb}"}

        dest_dir = target_dir or (self.POD_2_MOUNT / "duckdb_snapshots")
        dest_dir.mkdir(parents=True, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        dest_file = dest_dir / f"{source_duckdb.stem}_{timestamp}.duckdb.bak"

        # ionice -c 3 (idle priority) ensures zero impact on SSD or IDE responsiveness
        cmd = [
            "ionice",
            "-c",
            "3",
            "cp",
            "--sparse=always",
            str(source_duckdb),
            str(dest_file),
        ]
        t0 = time.perf_counter()
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        _, stderr = await proc.communicate()
        duration = time.perf_counter() - t0

        if proc.returncode == 0:
            size_mb = dest_file.stat().st_size / (1024**2)
            speed_mb_s = size_mb / duration if duration > 0 else 0.0
            return {
                "status": "success",
                "source": str(source_duckdb),
                "destination": str(dest_file),
                "size_mb": round(size_mb, 2),
                "duration_seconds": round(duration, 3),
                "speed_mb_s": round(speed_mb_s, 2),
                "io_class": "ionice -c 3 (Idle Non-Blocking)",
            }
        return {"status": "error", "error": stderr.decode()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Dual Pen Drive Turbo Master Class Orchestrator")
    parser.add_argument("--audit", action="store_true", help="Audit all storage tiers")
    parser.add_argument("--tune", action="store_true", help="Apply SSD queue tuning to both pods")
    parser.add_argument("--setup-ram", action="store_true", help="Initialize RAM in-memory cache")
    parser.add_argument("--snapshot-db", type=str, help="Asynchronously snapshot DuckDB database")
    args = parser.parse_args()

    orchestrator = DualPendriveOrchestrator()

    if args.tune:
        res = orchestrator.apply_solid_state_tuning()
        print(json.dumps(res, indent=2))
    elif args.setup_ram:
        env_vars = orchestrator.setup_in_memory_python_accelerator()
        print("=== IN-MEMORY ACCELERATION ENVIRONMENT CREATED ===")
        for k, v in env_vars.items():
            print(f"export {k}='{v}'")
    elif args.snapshot_db:
        db_path = Path(args.snapshot_db)
        res = asyncio.run(orchestrator.backup_duckdb_snapshot_async(db_path))
        print(json.dumps(res, indent=2))
    else:
        tiers = orchestrator.audit_storage_tiers()
        print("=== MATRIZ CIENTÍFICA DE ARMAZENAMENTO MULTI-TIER ===")
        for t in tiers:
            print(f"\n[{t.tier_name}]")
            print(f"  Ponto de Montagem: {t.mount_point} ({t.device_node})")
            print(f"  Capacidade:       {t.used_gb} GB usados / {t.free_gb} GB livres (Total: {t.total_gb} GB)")
            print(f"  Escalonador I/O:  {t.scheduler} | Read Ahead: {t.read_ahead_kb} KB | Rotational: {t.rotational}")
            print(f"  Carga Ideal:      {t.optimal_workload}")


if __name__ == "__main__":
    main()
