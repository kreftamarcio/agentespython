#!/usr/bin/env python3
"""Unit tests for 500GB -> USB 120GB Hub & IDE Master Class cloner."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HUB_ROOT / "scripts"))

import masterclass_clone_hub_ide_usb_120gb as usb_clone


def test_parse_rsync_stats_extracts_counts() -> None:
    sample = """
Number of files: 1,240 (reg: 1,100, dir: 140)
Number of regular files transferred: 42
Total file size: 104,857,600 bytes
Total transferred file size: 10,485,760 bytes
"""
    files, mb = usb_clone._parse_rsync_stats(sample)
    assert files == 42
    assert mb == 10.0

    pt_br_sample = """
Number of regular files transferred: 6.973
Total transferred file size: 10.485.760 bytes
"""
    pt_files, pt_mb = usb_clone._parse_rsync_stats(pt_br_sample)
    assert pt_files == 6973
    assert pt_mb == 10.0


def test_canonicalize_usb_configs_rewrites_hdd_offload_paths(tmp_path: Path) -> None:
    usb_home = tmp_path / "usb" / "home" / "doido"
    (usb_home / ".config" / "Code" / "User").mkdir(parents=True)
    (usb_home / ".config" / "systemd" / "user").mkdir(parents=True)
    (usb_home / ".local" / "share" / "clickup_ssd" / "config").mkdir(parents=True)
    (usb_home / ".local" / "share" / "clickup_ssd" / "app_root").mkdir(parents=True)
    (usb_home / "05_meu_hub_privado" / "ai-engineer-skills-hub" / ".venv" / "bin").mkdir(parents=True)
    (usb_home / "05_meu_hub_privado" / "ai-engineer-skills-hub" / "src").mkdir(parents=True)

    mcp_file = usb_home / ".config" / "Code" / "User" / "mcp.json"
    mcp_file.write_text(
        json.dumps(
            {
                "servers": {
                    "hub": {
                        "command": "/media/doido/DADOS/01_DEV_WORKSPACE/05_meu_hub_privado/ai-engineer-skills-hub/.venv/bin/python"
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    svc_file = usb_home / ".config" / "systemd" / "user" / "coder-server.service"
    svc_file.write_text(
        'Environment="CODER_CACHE_DIRECTORY=/media/doido/DADOS/05_SSD_OFFLOAD/coder_cache"\n',
        encoding="utf-8",
    )
    venv_cli = usb_home / "05_meu_hub_privado" / "ai-engineer-skills-hub" / ".venv" / "bin" / "ruff"
    venv_cli.write_text(
        "#!/media/doido/DADOS/01_DEV_WORKSPACE/05_meu_hub_privado/ai-engineer-skills-hub/.venv/bin/python\nprint('ok')\n",
        encoding="utf-8",
    )

    rewrites = usb_clone.canonicalize_usb_configs(usb_home=usb_home, dry_run=False)
    assert rewrites >= 7

    parsed_mcp = json.loads(mcp_file.read_text(encoding="utf-8"))
    assert parsed_mcp["servers"]["hub"]["command"] == "/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/.venv/bin/python"
    assert "/home/doido/.cache/coder" in svc_file.read_text(encoding="utf-8")
    assert venv_cli.read_text(encoding="utf-8").startswith("#!/home/doido/05_meu_hub_privado/")
    assert os.readlink(usb_home / ".config" / "ClickUp") == "/home/doido/.local/share/clickup_ssd/config"
    assert os.readlink(usb_home / ".local" / "opt" / "clickup") == "/home/doido/.local/share/clickup_ssd/app_root"


def test_canonical_sha256_normalizes_hdd_and_canonical_roots(tmp_path: Path) -> None:
    f1 = tmp_path / "pc.json"
    f2 = tmp_path / "usb.json"
    f1.write_text('{"cmd": "/media/doido/DADOS/01_DEV_WORKSPACE/05_meu_hub_privado/a"}', encoding="utf-8")
    f2.write_text('{"cmd": "/home/doido/05_meu_hub_privado/a"}', encoding="utf-8")
    assert usb_clone.canonical_sha256(f1) == usb_clone.canonical_sha256(f2)


def test_build_clone_manifest_covers_hub_vscode_and_agentespython(tmp_path: Path) -> None:
    fake_home = tmp_path / "home"
    fake_hdd = tmp_path / "hdd_hub"
    (fake_home / ".local").mkdir(parents=True)
    for d in ("node", "lib", "opt"):
        (fake_home / ".local" / d).mkdir()
    manifest = usb_clone.build_clone_manifest(pc_home=fake_home, hdd_hub_parent=fake_hdd)
    names = {item.name for item in manifest}
    assert "hub_ai_engineer_skills" in names
    assert "vscode_extensions_and_plugins" in names
    assert "vscode_user_settings_apis_mcps" in names
    assert "continue_dev_unified" in names
    assert "kilo_code_config" in names
    assert "claude_code_cli" in names
    assert "gemini_cli_config" in names
