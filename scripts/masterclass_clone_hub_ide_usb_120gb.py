#!/usr/bin/env python3
"""Master Class de Clonagem Integral 500GB -> SSD USB 120GB (/agentes-power + /agentespython + VS Code + CLIs).

Sincroniza com fidelidade L9, zero-dataloss e portabilidade autocontida:
  1. Hub completo (`/media/doido/DADOS/01_DEV_WORKSPACE/05_meu_hub_privado/*` -> `$USB/home/doido/05_meu_hub_privado/`),
     incluindo `ai-engineer-skills-hub`, `.venv`, DuckDBs, skills, MCPs, kernels C++20 e scripts.
  2. VS Code IDE completo (`~/.vscode/extensions`, `~/.config/Code/User`, `~/.vscode-oss-shared`,
     `~/.vscode-shared`, `~/.local/opt/vscode`) com TODAS as APIs, settings e extensoes.
  3. `/agentespython` e ecossistema Multi-IDE/CLI (`Continue`, `Kilo`, `Roo`, `Cline`, `Qwen`, `TRAE/MarsCode`,
     `Copilot`, `Codex`, `Claude Code CLI`, `Gemini CLI`, `Antigravity CLI & IDE`, `ClickUp Brain MAX`, `code-server`).
  4. Runtimes portateis (`~/.local/node`, `~/.local/lib`, `~/.local/opt/*`, `~/.local/bin`, `~/bin`,
     `~/.local/share/clickup_ssd`, `~/.config/systemd/user`) com dereferenciamento de offloads e
     reescrita canonica de caminhos (`/home/doido/05_meu_hub_privado`) para boot isolado sem HDD `/media/doido/DADOS`.
  5. Auditoria criptografica SHA-256 bit-a-bit + recibo telemetrico DuckDB/JSON (zero vazamento de segredos).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import duckdb
from pydantic import BaseModel, ConfigDict

CANONICAL_HUB_PARENT = "/home/doido/05_meu_hub_privado"
HDD_HUB_PARENT = "/media/doido/DADOS/01_DEV_WORKSPACE/05_meu_hub_privado"
HDD_OFFLOAD_ROOT = "/media/doido/DADOS/05_SSD_OFFLOAD"
DEFAULT_USB_MOUNT = Path("/media/doido/9e7dd9c1-de13-48e8-a45f-155778814374")


@dataclass(frozen=True, slots=True)
class CloneSyncItem:
    """Single unit of synchronization between local PC storage and external 120 GB USB SSD."""

    name: str
    category: str
    source_path: Path
    target_rel_path: str
    dereference_symlinks: bool = False
    delete_extraneous: bool = False
    excludes: tuple[str, ...] = ()
    is_file: bool = False


class DriveSpaceSnapshot(BaseModel):
    """Filesystem capacity metrics collected via statvfs."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    mount_point: str
    total_gb: float
    used_gb: float
    free_gb: float
    usage_pct: float


class SyncStepResult(BaseModel):
    """Execution telemetry for one rsync synchronization unit."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    name: str
    category: str
    status: str
    duration_s: float
    transferred_mb: float
    files_transferred: int
    source: str
    target: str


class Sha256ParityCheck(BaseModel):
    """Bit-level SHA-256 verification between canonicalized PC source and USB target."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    relative_path: str
    source_sha256: str
    target_sha256: str
    matched: bool


class UsbCloneMasterclassReceipt(BaseModel):
    """Formal L9 Coronel Revisor audit receipt for PC -> USB 120GB clone."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    receipt_id: str
    cloned_at_utc: str
    dry_run: bool
    usb_mount: str
    usb_space_before: DriveSpaceSnapshot
    usb_space_after: DriveSpaceSnapshot
    steps_completed: int
    steps_skipped: int
    steps_failed: int
    total_transferred_mb: float
    total_files_transferred: int
    total_duration_s: float
    effective_throughput_mb_s: float
    portability_rewrites: int
    sha256_verified_count: int
    sha256_all_matched: bool
    coronel_verdict: str


def read_drive_space(path: Path) -> DriveSpaceSnapshot:
    """Inspect real filesystem usage and available headroom for a mount path."""
    st = os.statvfs(path)
    total = st.f_blocks * st.f_frsize
    free = st.f_bavail * st.f_frsize
    used = (st.f_blocks - st.f_bfree) * st.f_frsize
    gb = 1024**3
    pct = (used / total * 100.0) if total > 0 else 0.0
    return DriveSpaceSnapshot(
        mount_point=str(path),
        total_gb=round(total / gb, 2),
        used_gb=round(used / gb, 2),
        free_gb=round(free / gb, 2),
        usage_pct=round(pct, 2),
    )


def detect_usb_ssd_mount(preferred_mount: Path = DEFAULT_USB_MOUNT) -> Path:
    """Locate the external 120 GB USB SSD mountpoint dynamically via lsblk or preferred path."""
    if preferred_mount.exists() and (preferred_mount / "home" / "doido").exists():
        return preferred_mount
    try:
        proc = subprocess.run(
            ["lsblk", "-J", "-o", "NAME,SIZE,TRAN,TYPE,MOUNTPOINTS"],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
        if proc.returncode == 0 and proc.stdout:
            data = json.loads(proc.stdout)
            for dev in data.get("blockdevices", []):
                if dev.get("tran") != "usb":
                    continue
                for child in dev.get("children", []):
                    for mp in child.get("mountpoints") or []:
                        if mp and (Path(mp) / "home" / "doido").exists():
                            return Path(mp)
    except (OSError, json.JSONDecodeError, subprocess.TimeoutExpired):
        pass
    raise FileNotFoundError("External 120 GB USB SSD mountpoint not found under /media/doido.")


def build_clone_manifest(
    pc_home: Path | None = None,
    hdd_hub_parent: Path | None = None,
) -> list[CloneSyncItem]:
    """Build the ordered manifest of Hub, VS Code, /agentespython, CLI APIs, and runtimes."""
    home = pc_home or Path.home()
    resolved_hub_parent = hdd_hub_parent or (home / "05_meu_hub_privado").resolve()

    hub_excludes = (
        "__pycache__/",
        ".pytest_cache/",
        ".mypy_cache/",
        ".ruff_cache/",
        "*.pyc",
    )
    items: list[CloneSyncItem] = [
        # Block 1: Complete Hub Workspace (dereferenced onto real directory on USB SSD)
        CloneSyncItem(
            name="hub_ai_engineer_skills",
            category="hub",
            source_path=resolved_hub_parent / "ai-engineer-skills-hub",
            target_rel_path="05_meu_hub_privado/ai-engineer-skills-hub",
            dereference_symlinks=False,
            delete_extraneous=False,
            excludes=hub_excludes,
        ),
        CloneSyncItem(
            name="hub_agent_stack",
            category="hub",
            source_path=resolved_hub_parent / "agent-stack",
            target_rel_path="05_meu_hub_privado/agent-stack",
            excludes=("__pycache__/", "*.pyc"),
        ),
        CloneSyncItem(
            name="hub_cyber_vault",
            category="hub",
            source_path=resolved_hub_parent / "agentes-power-cyber-vault",
            target_rel_path="05_meu_hub_privado/agentes-power-cyber-vault",
        ),
        CloneSyncItem(
            name="hub_kreftamarcio",
            category="hub",
            source_path=resolved_hub_parent / "kreftamarcio",
            target_rel_path="05_meu_hub_privado/kreftamarcio",
            excludes=("__pycache__/",),
        ),
        CloneSyncItem(
            name="hub_psique_sophia",
            category="hub",
            source_path=resolved_hub_parent / "psique-sophia",
            target_rel_path="05_meu_hub_privado/psique-sophia",
            excludes=("__pycache__/",),
        ),
        # Block 2: VS Code IDE Extensions, Settings, APIs, MCPs & Global Storage
        CloneSyncItem(
            name="vscode_extensions_and_plugins",
            category="vscode",
            source_path=home / ".vscode",
            target_rel_path=".vscode",
            dereference_symlinks=False,
            delete_extraneous=True,
            excludes=("extensions/kreftamarcio.clickup-brain-max-coder-3.0.0/", "extensions/kreftamarcio.clickup-brain-max-coder-3.1.0/"),
        ),
        CloneSyncItem(
            name="vscode_user_settings_apis_mcps",
            category="vscode",
            source_path=home / ".config" / "Code" / "User",
            target_rel_path=".config/Code/User",
            delete_extraneous=False,
            excludes=("*.bak*", "*.backup*", "History/*/"),
        ),
        CloneSyncItem(
            name="vscode_oss_shared",
            category="vscode",
            source_path=home / ".vscode-oss-shared",
            target_rel_path=".vscode-oss-shared",
        ),
        CloneSyncItem(
            name="vscode_shared",
            category="vscode",
            source_path=home / ".vscode-shared",
            target_rel_path=".vscode-shared",
        ),
        # Block 3: All Multi-IDE AI Extensions, /agentespython & CLI Configs/APIs
        CloneSyncItem(
            name="continue_dev_unified",
            category="ide_ai",
            source_path=home / ".continue",
            target_rel_path=".continue",
            delete_extraneous=False,
        ),
        CloneSyncItem(
            name="kilo_code_config",
            category="ide_ai",
            source_path=home / ".config" / "kilo",
            target_rel_path=".config/kilo",
        ),
        CloneSyncItem(
            name="kilo_home",
            category="ide_ai",
            source_path=home / ".kilo",
            target_rel_path=".kilo",
        ),
        CloneSyncItem(
            name="kilo_local_auth",
            category="ide_ai",
            source_path=home / ".local" / "share" / "kilo",
            target_rel_path=".local/share/kilo",
        ),
        CloneSyncItem(
            name="cline_cli_settings",
            category="ide_ai",
            source_path=home / ".cline",
            target_rel_path=".cline",
        ),
        CloneSyncItem(
            name="qwen_code_settings",
            category="ide_ai",
            source_path=home / ".qwen",
            target_rel_path=".qwen",
        ),
        CloneSyncItem(
            name="trae_settings",
            category="ide_ai",
            source_path=home / ".trae",
            target_rel_path=".trae",
        ),
        CloneSyncItem(
            name="marscode_stack",
            category="ide_ai",
            source_path=home / ".marscode",
            target_rel_path=".marscode",
            excludes=("Cache/", "Code Cache/", "GPUCache/", "logs/", "CachedData/"),
        ),
        CloneSyncItem(
            name="copilot_and_codex",
            category="ide_ai",
            source_path=home / ".copilot",
            target_rel_path=".copilot",
        ),
        CloneSyncItem(
            name="codex_cli",
            category="ide_ai",
            source_path=home / ".codex",
            target_rel_path=".codex",
        ),
        CloneSyncItem(
            name="claude_code_cli",
            category="cli_ai",
            source_path=home / ".claude",
            target_rel_path=".claude",
        ),
        CloneSyncItem(
            name="gemini_cli_config",
            category="cli_ai",
            source_path=home / ".gemini" / "config",
            target_rel_path=".gemini/config",
            dereference_symlinks=False,
        ),
        CloneSyncItem(
            name="gemini_skills_dir",
            category="cli_ai",
            source_path=home / ".gemini" / "skills",
            target_rel_path=".gemini/skills",
            dereference_symlinks=False,
        ),
        CloneSyncItem(
            name="gemini_account_profiles",
            category="cli_ai",
            source_path=home / ".gemini" / "account_profiles",
            target_rel_path=".gemini/account_profiles",
        ),
        CloneSyncItem(
            name="gemini_browser_profiles",
            category="cli_ai",
            source_path=home / ".gemini" / "browser_auth_profiles",
            target_rel_path=".gemini/browser_auth_profiles",
        ),
        CloneSyncItem(
            name="gemini_bin_dir",
            category="cli_ai",
            source_path=home / ".gemini" / "bin",
            target_rel_path=".gemini/bin",
        ),
        CloneSyncItem(
            name="antigravity_cli_dir",
            category="cli_ai",
            source_path=home / ".gemini" / "antigravity-cli",
            target_rel_path=".gemini/antigravity-cli",
            dereference_symlinks=False,
        ),
        CloneSyncItem(
            name="antigravity_core_configs_and_mcps",
            category="cli_ai",
            source_path=home / ".gemini" / "antigravity",
            target_rel_path=".gemini/antigravity",
            dereference_symlinks=False,
            excludes=("brain/", "conversations/", "scratch/", "worktrees/", "log/", "cache/"),
        ),
        CloneSyncItem(
            name="antigravity_user_mcp",
            category="ide_ai",
            source_path=home / ".config" / "Antigravity" / "User",
            target_rel_path=".config/Antigravity/User",
            excludes=("History/", "workspaceStorage/"),
        ),
        CloneSyncItem(
            name="antigravity_ide_user_mcp",
            category="ide_ai",
            source_path=home / ".config" / "Antigravity IDE" / "User",
            target_rel_path=".config/Antigravity IDE/User",
            excludes=("History/", "workspaceStorage/"),
        ),
        # Block 4: Credentials, Systemd Daemons, Launchers, ClickUp SSD & Portable Runtimes
        CloneSyncItem(
            name="user_bin_wrappers",
            category="runtime",
            source_path=home / "bin",
            target_rel_path="bin",
        ),
        CloneSyncItem(
            name="local_bin_tools",
            category="runtime",
            source_path=home / ".local" / "bin",
            target_rel_path=".local/bin",
        ),
        CloneSyncItem(
            name="systemd_user_services",
            category="runtime",
            source_path=home / ".config" / "systemd" / "user",
            target_rel_path=".config/systemd/user",
        ),
        CloneSyncItem(
            name="clickup_ssd_runtime",
            category="runtime",
            source_path=home / ".local" / "share" / "clickup_ssd",
            target_rel_path=".local/share/clickup_ssd",
            excludes=("Crashpad/", "Cache/", "Code Cache/", "GPUCache/"),
        ),
        CloneSyncItem(
            name="code_server_runtime",
            category="runtime",
            source_path=home / ".local" / "share" / "code-server",
            target_rel_path=".local/share/code-server",
            excludes=("logs/", "coder-logs/", "CachedExtensionVSIXs/"),
        ),
        CloneSyncItem(
            name="local_node_offload_portable",
            category="runtime",
            source_path=(home / ".local" / "node").resolve(),
            target_rel_path=".local/node",
            dereference_symlinks=False,
            excludes=("_cacache/",),
        ),
        CloneSyncItem(
            name="local_lib_offload_portable",
            category="runtime",
            source_path=(home / ".local" / "lib").resolve(),
            target_rel_path=".local/lib",
            dereference_symlinks=False,
        ),
        CloneSyncItem(
            name="local_opt_apps_portable",
            category="runtime",
            source_path=(home / ".local" / "opt").resolve(),
            target_rel_path=".local/opt",
            dereference_symlinks=False,
            excludes=("clickup.hdd_bak_*", "clickup"),
        ),
        CloneSyncItem(
            name="kaggle_creds",
            category="auth",
            source_path=home / ".kaggle",
            target_rel_path=".kaggle",
        ),
        CloneSyncItem(
            name="modelscope_auth",
            category="auth",
            source_path=home / ".modelscope",
            target_rel_path=".modelscope",
        ),
        CloneSyncItem(
            name="perplexity_oauth",
            category="auth",
            source_path=home / ".config" / "perplexity",
            target_rel_path=".config/perplexity",
        ),
        CloneSyncItem(
            name="github_gh_auth",
            category="auth",
            source_path=home / ".config" / "gh",
            target_rel_path=".config/gh",
        ),
        CloneSyncItem(
            name="huggingface_cache_token",
            category="auth",
            source_path=home / ".cache" / "huggingface" / "token",
            target_rel_path=".cache/huggingface/token",
            is_file=True,
        ),
        # Key root dotfiles & auth files
        CloneSyncItem(
            name="home_env",
            category="auth",
            source_path=home / ".env",
            target_rel_path=".env",
            is_file=True,
        ),
        CloneSyncItem(
            name="home_claude_json",
            category="auth",
            source_path=home / ".claude.json",
            target_rel_path=".claude.json",
            is_file=True,
        ),
        CloneSyncItem(
            name="home_gitconfig",
            category="auth",
            source_path=home / ".gitconfig",
            target_rel_path=".gitconfig",
            is_file=True,
        ),
        CloneSyncItem(
            name="home_git_credentials",
            category="auth",
            source_path=home / ".git-credentials",
            target_rel_path=".git-credentials",
            is_file=True,
        ),
        CloneSyncItem(
            name="home_bashrc",
            category="auth",
            source_path=home / ".bashrc",
            target_rel_path=".bashrc",
            is_file=True,
        ),
        CloneSyncItem(
            name="home_profile",
            category="auth",
            source_path=home / ".profile",
            target_rel_path=".profile",
            is_file=True,
        ),
        CloneSyncItem(
            name="chrome_flags_turbo",
            category="runtime",
            source_path=home / ".config" / "chrome-flags.conf",
            target_rel_path=".config/chrome-flags.conf",
            is_file=True,
        ),
        CloneSyncItem(
            name="gemini_root_oauth",
            category="auth",
            source_path=home / ".gemini" / "oauth_creds.json",
            target_rel_path=".gemini/oauth_creds.json",
            is_file=True,
        ),
        CloneSyncItem(
            name="gemini_root_settings",
            category="auth",
            source_path=home / ".gemini" / "settings.json",
            target_rel_path=".gemini/settings.json",
            is_file=True,
        ),
        CloneSyncItem(
            name="gemini_root_md",
            category="auth",
            source_path=home / ".gemini" / "GEMINI.md",
            target_rel_path=".gemini/GEMINI.md",
            is_file=True,
        ),
        CloneSyncItem(
            name="gemini_google_accounts",
            category="auth",
            source_path=home / ".gemini" / "google_accounts.json",
            target_rel_path=".gemini/google_accounts.json",
            is_file=True,
        ),
        CloneSyncItem(
            name="zed_ide_config",
            category="ide_ai",
            source_path=home / ".config" / "zed",
            target_rel_path=".config/zed",
        ),
        CloneSyncItem(
            name="firecrawl_vault_json",
            category="auth",
            source_path=home / ".firecrawl_vault.json",
            target_rel_path=".firecrawl_vault.json",
            is_file=True,
        ),
        CloneSyncItem(
            name="firecrawl_cli_dir",
            category="auth",
            source_path=home / ".firecrawl",
            target_rel_path=".firecrawl",
        ),
        CloneSyncItem(
            name="huggingface_home_dir",
            category="auth",
            source_path=home / ".huggingface",
            target_rel_path=".huggingface",
        ),
        CloneSyncItem(
            name="rclone_cloud_mounts",
            category="auth",
            source_path=home / ".config" / "rclone",
            target_rel_path=".config/rclone",
        ),
        CloneSyncItem(
            name="gcloud_cli_config",
            category="auth",
            source_path=home / ".config" / "gcloud",
            target_rel_path=".config/gcloud",
            excludes=("logs/",),
        ),
        CloneSyncItem(
            name="vscode_google_extension_auth",
            category="vscode",
            source_path=home / ".cache" / "google-vscode-extension",
            target_rel_path=".cache/google-vscode-extension",
        ),
        CloneSyncItem(
            name="vscode_cloudcode_cache",
            category="vscode",
            source_path=home / ".cache" / "cloud-code",
            target_rel_path=".cache/cloud-code",
        ),
        CloneSyncItem(
            name="chrome_flatpak_flags",
            category="runtime",
            source_path=home / ".var" / "app" / "com.google.Chrome" / "config" / "chrome-flags.conf",
            target_rel_path=".var/app/com.google.Chrome/config/chrome-flags.conf",
            is_file=True,
        ),
        CloneSyncItem(
            name="chrome_brain_max_extension",
            category="runtime",
            source_path=home / ".var" / "app" / "com.google.Chrome" / "config" / "google-chrome" / "Profile 3" / "Extensions" / "bpanegeigcjabmofichmidnfmfhomkgo",
            target_rel_path=".var/app/com.google.Chrome/config/google-chrome/Profile 3/Extensions/bpanegeigcjabmofichmidnfmfhomkgo",
        ),
        CloneSyncItem(
            name="local_applications_desktop",
            category="runtime",
            source_path=home / ".local" / "share" / "applications",
            target_rel_path=".local/share/applications",
        ),
        CloneSyncItem(
            name="gemini_projects_json",
            category="auth",
            source_path=home / ".gemini" / "projects.json",
            target_rel_path=".gemini/projects.json",
            is_file=True,
        ),
    ]
    return items


def _parse_rsync_stats(output: str) -> tuple[int, float]:
    """Parse number of regular files transferred and bytes sent from rsync --stats output."""
    files_transferred = 0
    bytes_transferred = 0
    m_files = re.search(r"Number of regular files transferred:\s*([\d,.]+)", output)
    if m_files:
        files_transferred = int(m_files.group(1).replace(",", "").replace(".", ""))
    m_bytes = re.search(r"Total transferred file size:\s*([\d,.]+)", output)
    if m_bytes:
        bytes_transferred = int(m_bytes.group(1).replace(",", "").replace(".", ""))
    return files_transferred, round(bytes_transferred / (1024 * 1024), 3)


def _prepare_target_container(target: Path, is_file: bool, deref: bool) -> None:
    """Replace any dangling/old symlink at target root with a real directory when dereferencing."""
    if is_file:
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink():
            target.unlink()
        return
    if target.is_symlink():
        # Convert target symlink (from old HDD offload) into real directory on 120 GB USB SSD
        target.unlink()
    target.mkdir(parents=True, exist_ok=True)


def run_sync_item(item: CloneSyncItem, usb_home: Path, dry_run: bool = False, force: bool = False) -> SyncStepResult:
    """Execute incremental (or forced checksum/ignore-times) rsync for one manifest item."""
    t0 = time.perf_counter()
    target = usb_home / item.target_rel_path
    if not item.source_path.exists():
        return SyncStepResult(
            name=item.name,
            category=item.category,
            status="skipped_missing",
            duration_s=0.0,
            transferred_mb=0.0,
            files_transferred=0,
            source=str(item.source_path),
            target=str(target),
        )

    if not dry_run:
        _prepare_target_container(target, item.is_file, item.dereference_symlinks)

    cmd = ["rsync", "-a", "--stats", "--no-specials", "--no-devices"]
    if force:
        cmd.append("--checksum")
        if item.category in ("auth", "ide_ai", "cli_ai", "vscode"):
            cmd.append("--ignore-times")
    if item.dereference_symlinks:
        cmd.append("-L")
    if item.delete_extraneous and not item.is_file:
        cmd.append("--delete")
    if dry_run:
        cmd.append("--dry-run")
    for pat in item.excludes:
        cmd.append(f"--exclude={pat}")

    src_arg = str(item.source_path) if item.is_file else f"{item.source_path}/"
    dst_arg = str(target) if item.is_file else f"{target}/"
    cmd.extend([src_arg, dst_arg])

    rsync_env = {**os.environ, "LC_ALL": "C"}
    proc = subprocess.run(cmd, capture_output=True, text=True, env=rsync_env, check=False)
    elapsed = round(time.perf_counter() - t0, 3)
    files_cnt, mb = _parse_rsync_stats(proc.stdout)
    # rsync code 24 can occur on vanished log/temp files; treat cleanly
    ok = proc.returncode in (0, 24)
    return SyncStepResult(
        name=item.name,
        category=item.category,
        status="ok" if ok else f"error_rc_{proc.returncode}",
        duration_s=elapsed,
        transferred_mb=mb,
        files_transferred=files_cnt,
        source=str(item.source_path),
        target=str(target),
    )


def canonicalize_usb_configs(usb_home: Path, dry_run: bool = False) -> int:
    """Rewrite HDD offload references and ensure self-contained symlinks on the USB 120 GB SSD."""
    if dry_run:
        return 0

    rewrites = 0
    # 1. Self-contained symlinks for ClickUp SSD, Hub src, and Chrome config
    symlink_specs = (
        (usb_home / ".config" / "ClickUp", Path("/home/doido/.local/share/clickup_ssd/config")),
        (usb_home / ".local" / "opt" / "clickup", Path("/home/doido/.local/share/clickup_ssd/app_root")),
        (usb_home / "src", Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/src")),
        (usb_home / ".config" / "kaggle", Path("/home/doido/.kaggle")),
    )
    for link_path, target_dest in symlink_specs:
        link_path.parent.mkdir(parents=True, exist_ok=True)
        if link_path.is_symlink():
            if os.readlink(link_path) != str(target_dest):
                link_path.unlink()
                link_path.symlink_to(target_dest)
                rewrites += 1
        elif link_path.exists() and link_path.is_dir() and link_path.name.lower() == "clickup":
            shutil.rmtree(link_path)
            link_path.symlink_to(target_dest)
            rewrites += 1
        elif not link_path.exists():
            link_path.symlink_to(target_dest)
            rewrites += 1

    # Ensure mount/cache directories expected by systemd user services exist on USB root
    for d in (
        usb_home / "cloudflare-r2",
        usb_home / "GoogleDrive",
        usb_home / ".cache" / "uv",
        usb_home / ".cache" / "coder",
    ):
        d.mkdir(parents=True, exist_ok=True)

    # 2. Rewrite absolute /media/doido/DADOS/... paths in critical USB configs & systemd units
    config_candidates = [
        usb_home / ".config" / "Code" / "User" / "mcp.json",
        usb_home / ".config" / "Code" / "User" / "settings.json",
        usb_home / ".config" / "Antigravity" / "User" / "mcp.json",
        usb_home / ".config" / "Antigravity" / "User" / "settings.json",
        usb_home / ".config" / "Antigravity IDE" / "User" / "mcp.json",
        usb_home / ".config" / "Antigravity IDE" / "User" / "settings.json",
        usb_home / ".config" / "zed" / "settings.json",
        usb_home / ".gemini" / "config" / "mcp_config.json",
        usb_home / ".gemini" / "antigravity" / "mcp_config.json",
        usb_home / ".continue" / "config.json",
        usb_home / ".continue" / "config.yaml",
        usb_home / ".config" / "kilo" / "kilo.jsonc",
        usb_home / ".claude" / "settings.json",
        usb_home / ".config" / "systemd" / "user" / "coder-server.service",
        usb_home / ".config" / "systemd" / "user" / "clickup-code-server.service",
        usb_home / ".config" / "systemd" / "user" / "clickup-brain-proxy.service",
        usb_home / "05_meu_hub_privado" / "ai-engineer-skills-hub" / ".mcp.json",
        usb_home / "05_meu_hub_privado" / "ai-engineer-skills-hub" / ".vscode" / "mcp.json",
        usb_home / "05_meu_hub_privado" / "ai-engineer-skills-hub" / ".venv" / "pyvenv.cfg",
    ]
    for cfg in config_candidates:
        if not cfg.exists() or not cfg.is_file():
            continue
        raw = cfg.read_text(encoding="utf-8", errors="ignore")
        updated = raw.replace(HDD_HUB_PARENT, CANONICAL_HUB_PARENT)
        updated = updated.replace(f"{HDD_OFFLOAD_ROOT}/coder_cache", "/home/doido/.cache/coder")
        updated = updated.replace(f"{HDD_OFFLOAD_ROOT}/uv_cache", "/home/doido/.cache/uv")
        if updated != raw:
            cfg.write_text(updated, encoding="utf-8")
            rewrites += 1

    # 3. Canonicalize any HDD-path shebangs in USB .venv/bin scripts
    usb_venv_bin = usb_home / "05_meu_hub_privado" / "ai-engineer-skills-hub" / ".venv" / "bin"
    if usb_venv_bin.exists():
        old_shebang = f"#!{HDD_HUB_PARENT}/"
        for script_file in usb_venv_bin.iterdir():
            if not script_file.is_file() or script_file.is_symlink():
                continue
            try:
                head = script_file.read_bytes()[:256]
                if old_shebang.encode("utf-8") in head:
                    full = script_file.read_text(encoding="utf-8", errors="ignore")
                    script_file.write_text(full.replace(HDD_HUB_PARENT, CANONICAL_HUB_PARENT), encoding="utf-8")
                    rewrites += 1
            except OSError:
                continue

    return rewrites


def canonical_sha256(path: Path) -> str:
    """Compute SHA-256 normalizing HDD symlink root -> canonical home hub path."""
    raw = path.read_bytes()
    normalized = raw.replace(HDD_HUB_PARENT.encode("utf-8"), CANONICAL_HUB_PARENT.encode("utf-8"))
    return hashlib.sha256(normalized).hexdigest()


def verify_critical_sha256_parity(pc_home: Path, usb_home: Path) -> list[Sha256ParityCheck]:
    """Verify bit-for-bit integrity across core Hub, VS Code, Continue, Zed, and CLI configs."""
    pairs = (
        ("05_meu_hub_privado/ai-engineer-skills-hub/src/agentes_python_hub.py", False),
        ("05_meu_hub_privado/ai-engineer-skills-hub/src/clickup_brain_proxy.py", False),
        ("05_meu_hub_privado/ai-engineer-skills-hub/src/hub_all_extensions_master_craver.py", False),
        ("05_meu_hub_privado/ai-engineer-skills-hub/src/orchestrated_auth_cravamento_master.py", False),
        ("05_meu_hub_privado/ai-engineer-skills-hub/.env", True),
        (".env", True),
        (".config/Code/User/settings.json", True),
        (".config/Code/User/mcp.json", True),
        (".continue/config.json", True),
        (".continue/config.yaml", True),
        (".continue/.env", True),
        (".config/zed/settings.json", True),
        (".firecrawl_vault.json", True),
        (".huggingface/token", True),
        (".config/rclone/rclone.conf", True),
        (".gemini/config/mcp_config.json", True),
        (".gemini/antigravity/mcp_config.json", True),
        (".claude/settings.json", True),
        (".claude/CLAUDE.md", False),
        (".config/kilo/kilo.jsonc", True),
    )
    results: list[Sha256ParityCheck] = []
    for rel, _secret in pairs:
        src = (pc_home / rel).resolve() if rel.startswith("05_meu_hub_privado") else (pc_home / rel)
        dst = usb_home / rel
        if not src.exists() or not dst.exists():
            results.append(
                Sha256ParityCheck(
                    relative_path=rel,
                    source_sha256="MISSING" if not src.exists() else canonical_sha256(src),
                    target_sha256="MISSING" if not dst.exists() else canonical_sha256(dst),
                    matched=False,
                )
            )
            continue
        s_hash = canonical_sha256(src)
        t_hash = canonical_sha256(dst)
        results.append(
            Sha256ParityCheck(
                relative_path=rel,
                source_sha256=s_hash,
                target_sha256=t_hash,
                matched=(s_hash == t_hash),
            )
        )
    return results


def persist_clone_telemetry(
    hub_root: Path,
    usb_home: Path,
    receipt: UsbCloneMasterclassReceipt,
    steps: list[SyncStepResult],
) -> Path:
    """Persist structured JSON receipt (on both PC and USB) and append DuckDB audit row."""
    payload = {
        "receipt": receipt.model_dump(),
        "steps": [s.model_dump() for s in steps],
    }
    pc_receipt = hub_root / "telemetry" / "usb_clone_masterclass_receipt.json"
    pc_receipt.parent.mkdir(parents=True, exist_ok=True)
    pc_receipt.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    usb_receipt = usb_home / "05_meu_hub_privado" / "ai-engineer-skills-hub" / "telemetry" / "usb_clone_masterclass_receipt.json"
    if usb_receipt.parent.exists():
        usb_receipt.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    db_path = hub_root / "telemetry" / "dual_drive_sync_telemetry.duckdb"
    try:
        con = duckdb.connect(str(db_path))
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS usb_clone_history (
                receipt_id VARCHAR,
                cloned_at_utc VARCHAR,
                usb_mount VARCHAR,
                free_before_gb DOUBLE,
                free_after_gb DOUBLE,
                transferred_mb DOUBLE,
                files_transferred BIGINT,
                duration_s DOUBLE,
                throughput_mb_s DOUBLE,
                sha256_verified BIGINT,
                verdict VARCHAR
            )
            """
        )
        con.execute(
            "INSERT INTO usb_clone_history VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                receipt.receipt_id,
                receipt.cloned_at_utc,
                receipt.usb_mount,
                receipt.usb_space_before.free_gb,
                receipt.usb_space_after.free_gb,
                receipt.total_transferred_mb,
                receipt.total_files_transferred,
                receipt.total_duration_s,
                receipt.effective_throughput_mb_s,
                receipt.sha256_verified_count,
                receipt.coronel_verdict,
            ],
        )
        con.close()
    except duckdb.Error:
        pass
    return pc_receipt


def execute_usb_clone_masterclass(
    usb_mount: Path | None = None,
    dry_run: bool = False,
    min_free_gb: float = 1.5,
    force: bool = False,
) -> tuple[UsbCloneMasterclassReceipt, list[SyncStepResult], list[Sha256ParityCheck]]:
    """Run the full 500GB -> USB 120GB Master Class synchronization and SHA-256 verification."""
    pc_home = Path.home()
    resolved_usb = usb_mount or detect_usb_ssd_mount()
    usb_home = resolved_usb / "home" / "doido"
    if not usb_home.exists():
        raise FileNotFoundError(f"Expected target user home on USB SSD: {usb_home}")

    space_before = read_drive_space(resolved_usb)
    if space_before.free_gb < min_free_gb:
        raise RuntimeError(
            f"Insufficient headroom on {resolved_usb}: {space_before.free_gb} GB free < {min_free_gb} GB minimum."
        )

    manifest = build_clone_manifest(pc_home=pc_home)
    t_all = time.perf_counter()
    step_results: list[SyncStepResult] = []
    for item in manifest:
        res = run_sync_item(item, usb_home=usb_home, dry_run=dry_run, force=force)
        step_results.append(res)

    rewrites = canonicalize_usb_configs(usb_home=usb_home, dry_run=dry_run)
    if not dry_run:
        subprocess.run(["sync"], check=False)

    total_duration = round(time.perf_counter() - t_all, 3)
    total_mb = round(sum(s.transferred_mb for s in step_results), 3)
    total_files = sum(s.files_transferred for s in step_results)
    completed = sum(1 for s in step_results if s.status == "ok")
    skipped = sum(1 for s in step_results if s.status == "skipped_missing")
    failed = sum(1 for s in step_results if s.status.startswith("error_"))

    parity = verify_critical_sha256_parity(pc_home, usb_home) if not dry_run else []
    all_matched = bool(parity) and all(p.matched for p in parity) if not dry_run else False

    space_after = read_drive_space(resolved_usb)
    throughput = round(total_mb / total_duration, 2) if total_duration > 0 else 0.0
    verdict = (
        "APPROVED_L9_BIT_EXACT"
        if (failed == 0 and (dry_run or all_matched))
        else "DEGRADED_CHECK_LOGS"
    )
    receipt = UsbCloneMasterclassReceipt(
        receipt_id=f"USB-CLONE-120GB-{datetime.now(UTC).strftime('%Y%m%d-%H%M%S')}",
        cloned_at_utc=datetime.now(UTC).isoformat(),
        dry_run=dry_run,
        usb_mount=str(resolved_usb),
        usb_space_before=space_before,
        usb_space_after=space_after,
        steps_completed=completed,
        steps_skipped=skipped,
        steps_failed=failed,
        total_transferred_mb=total_mb,
        total_files_transferred=total_files,
        total_duration_s=total_duration,
        effective_throughput_mb_s=throughput,
        portability_rewrites=rewrites,
        sha256_verified_count=len(parity),
        sha256_all_matched=all_matched,
        coronel_verdict=verdict,
    )
    if not dry_run:
        hub_root = (pc_home / "05_meu_hub_privado" / "ai-engineer-skills-hub").resolve()
        persist_clone_telemetry(hub_root=hub_root, usb_home=usb_home, receipt=receipt, steps=step_results)
    return receipt, step_results, parity


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Master Class Clone 500GB Hub+IDE -> USB SSD 120GB")
    parser.add_argument("--usb-mount", type=Path, default=None, help="Explicit mount path of external 120GB SSD")
    parser.add_argument("--dry-run", action="store_true", help="Compute transfer deltas without writing to USB SSD")
    parser.add_argument("--force", action="store_true", help="Force checksum/ignore-times overwrite parity across all configs and APIs")
    parser.add_argument("--json", action="store_true", help="Emit JSON receipt cleanly")
    args = parser.parse_args(argv)

    receipt, steps, parity = execute_usb_clone_masterclass(
        usb_mount=args.usb_mount,
        dry_run=args.dry_run,
        force=args.force,
    )
    if args.json:
        print(json.dumps({"receipt": receipt.model_dump(), "steps": [s.model_dump() for s in steps], "parity": [p.model_dump() for p in parity]}, indent=2))
        return 0 if receipt.steps_failed == 0 else 1

    print("=" * 84)
    print("⚡ MASTER CLASS CLONE SOBERANO: 500GB HUB + VS CODE + /AGENTESPYTHON -> USB SSD 120GB")
    print("=" * 84)
    print(f"  Mount USB 120GB : {receipt.usb_mount} ({'DRY-RUN' if receipt.dry_run else 'LIVE'})")
    print(f"  Espaco Antes    : {receipt.usb_space_before.used_gb} GB usado | {receipt.usb_space_before.free_gb} GB livre ({receipt.usb_space_before.usage_pct}%)")
    print(f"  Espaco Depois   : {receipt.usb_space_after.used_gb} GB usado | {receipt.usb_space_after.free_gb} GB livre ({receipt.usb_space_after.usage_pct}%)")
    print("-" * 84)
    for st in steps:
        print(f"  [{st.category:7s}] {st.name:36s} -> {st.status:15s} | {st.files_transferred:6d} arqs | {st.transferred_mb:9.2f} MB ({st.duration_s:.2f}s)")
    if parity:
        print("-" * 84)
        print("  Verificacao SHA-256 Bit-a-Bit:")
        for p in parity:
            flag = "OK" if p.matched else "MISMATCH"
            print(f"    [{flag:8s}] {p.relative_path} ({p.target_sha256[:12]})")
    print("=" * 84)
    print(
        f"  VEREDICTO L9: {receipt.coronel_verdict} | {receipt.steps_completed} OK / {receipt.steps_skipped} skip / {receipt.steps_failed} erro"
        f" | {receipt.total_transferred_mb:.2f} MB em {receipt.total_duration_s:.2f}s ({receipt.effective_throughput_mb_s:.2f} MB/s)"
        f" | Rewrites={receipt.portability_rewrites}"
    )
    return 0 if receipt.steps_failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
