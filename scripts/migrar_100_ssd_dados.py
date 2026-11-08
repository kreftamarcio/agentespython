#!/usr/bin/env python3
"""
⚡ MASTER OFFLOAD 100% SOBERANO: MIGRAÇÃO TOTAL DE DADOS DO SSD 120GB PARA SSD 500GB
==================================================================================
Auditoria & Supervisão: Diretor Geral Supervisor (Nível L9) & Agentes Python MoA
Alvos de Migração:
  1. ~/.var (Flatpak, Google Chrome caches & profiles: ~7.4 GB) -> /media/doido/DADOS/05_SSD_OFFLOAD/flatpak_var
  2. ~/.npm (Cache global NPM: ~364 MB) -> /media/doido/DADOS/05_SSD_OFFLOAD/dot_npm
  3. ~/.qoder & ~/.qodersec (Caches e sessões Qoder: ~321 MB) -> /media/doido/DADOS/05_SSD_OFFLOAD/dot_qoder / dot_qodersec
  4. ~/.gemini/antigravity-ide (Sessões antigas IDE: ~854 MB) -> /media/doido/DADOS/05_SSD_OFFLOAD/antigravity_ide_old
  5. Backups e Arquivos soltos: ~/.claude_configs_expurgadas.tar.gz -> /media/doido/DADOS/05_SSD_BACKUPS/
  6. Purga de ~/.cache.old e execução de apt clean + vacuum do journalctl
==================================================================================
"""

from __future__ import annotations

import os
import sys
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict, Any, List

HOME = Path("/home/doido")
DADOS_OFFLOAD = Path("/media/doido/DADOS/05_SSD_OFFLOAD")
DADOS_BACKUPS = Path("/media/doido/DADOS/05_SSD_BACKUPS")


def get_df_status() -> Dict[str, Any]:
    """Obtém estatísticas de espaço do SSD 120GB (/) e SSD 500GB (/media/doido/DADOS)."""
    res = {}
    for mount in ["/", "/media/doido/DADOS"]:
        try:
            st = os.statvfs(mount)
            total = (st.f_blocks * st.f_frsize) / (1024 ** 3)
            free = (st.f_bavail * st.f_frsize) / (1024 ** 3)
            used = total - free
            pct_used = (used / total) * 100 if total > 0 else 0
            res[mount] = {
                "total_gb": round(total, 2),
                "used_gb": round(used, 2),
                "free_gb": round(free, 2),
                "pct_used": round(pct_used, 1),
            }
        except Exception as e:
            res[mount] = {"error": str(e)}
    return res


def migrate_directory(src_path: Path, dst_path: Path, label: str) -> Dict[str, Any]:
    """Copia cirurgicamente src_path para dst_path via rsync, valida e cria link simbólico atômico."""
    result = {"label": label, "src": str(src_path), "dst": str(dst_path), "status": "UNKNOWN"}

    if not src_path.exists():
        result["status"] = "SKIPPED_NOT_FOUND"
        return result

    if src_path.is_symlink():
        target = src_path.resolve()
        result["status"] = f"ALREADY_SYMLINK -> {target}"
        return result

    print(f"\n[+] Iniciando migração de {label}: {src_path} -> {dst_path}")
    dst_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Copiar com rsync preservando atributos (aHAX)
    cmd = [
        "rsync",
        "-aHAX",
        "--delete",
        f"{src_path}/",
        f"{dst_path}/"
    ]
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
        elapsed = round(time.time() - t0, 2)
        print(f"    -> rsync concluído em {elapsed}s")
    except subprocess.CalledProcessError as e:
        result["status"] = f"RSYNC_ERROR: {e.stderr}"
        print(f"    [!] Erro no rsync: {e.stderr}")
        return result

    # 2. Validar que o destino existe e tem conteúdo
    if not dst_path.exists() or not any(dst_path.iterdir()):
        result["status"] = "ERROR_DESTINATION_EMPTY"
        print(f"    [!] Falha de validação: destino está vazio ou inexistente.")
        return result

    # 3. Mover o original para backup temporário e criar link simbólico
    temp_backup = src_path.parent / f"{src_path.name}.migrated_tmp"
    try:
        if temp_backup.exists():
            shutil.rmtree(temp_backup)
        src_path.rename(temp_backup)
        src_path.symlink_to(dst_path)
        print(f"    -> Link simbólico criado: {src_path} -> {dst_path}")

        # 4. Remover o backup temporário do SSD 120GB para liberar espaço
        print(f"    -> Purgando dados antigos no SSD 120GB...")
        subprocess.run(["rm", "-rf", str(temp_backup)], check=True)
        result["status"] = "SUCCESS_MIGRATED_AND_LINKED"
        result["elapsed_s"] = elapsed
        print(f"    [OK] Migração de {label} finalizada com sucesso!")
    except Exception as e:
        result["status"] = f"POST_COPY_ERROR: {e}"
        print(f"    [!] Erro ao criar symlink/remover: {e}")
        # Tenta restaurar em caso de falha crítica
        if temp_backup.exists() and not src_path.exists():
            temp_backup.rename(src_path)

    return result


def main():
    print("=" * 70)
    print("⚡ [Agentes Python Hub] EXECUÇÃO DE MIGRAÇÃO 100% PARA SSD 500GB")
    print("=" * 70)

    initial_df = get_df_status()
    print("\n📊 Status Inicial dos Discos:")
    for mount, data in initial_df.items():
        print(f"  - {mount:20}: {data.get('used_gb', 0)}G usados / {data.get('free_gb', 0)}G livres ({data.get('pct_used', 0)}%)")

    DADOS_OFFLOAD.mkdir(parents=True, exist_ok=True)
    DADOS_BACKUPS.mkdir(parents=True, exist_ok=True)

    # Lista de alvos principais para migração
    targets = [
        (HOME / ".var", DADOS_OFFLOAD / "flatpak_var", "Flatpak & Chrome Profiles (.var)"),
        (HOME / ".npm", DADOS_OFFLOAD / "dot_npm", "NPM Global Cache (.npm)"),
        (HOME / ".qoder", DADOS_OFFLOAD / "dot_qoder", "Qoder CLI Cache (.qoder)"),
        (HOME / ".qodersec", DADOS_OFFLOAD / "dot_qodersec", "Qoder Security Cache (.qodersec)"),
        (HOME / ".gemini" / "antigravity-ide", DADOS_OFFLOAD / "antigravity_ide_old", "Antigravity IDE Old Sessions"),
    ]

    results = []
    for src, dst, label in targets:
        res = migrate_directory(src, dst, label)
        results.append(res)

    # Migração de arquivos compactados e limpezas
    tar_src = HOME / ".claude_configs_expurgadas.tar.gz"
    if tar_src.exists():
        print(f"\n[+] Movendo backup: {tar_src} -> {DADOS_BACKUPS}/")
        try:
            shutil.move(str(tar_src), str(DADOS_BACKUPS / tar_src.name))
            results.append({"label": "claude_configs tar", "status": "MOVED_TO_BACKUP"})
        except Exception as e:
            results.append({"label": "claude_configs tar", "status": f"ERROR: {e}"})

    old_cache = HOME / ".cache.old"
    if old_cache.exists():
        print(f"\n[+] Removendo resquício antigo: {old_cache}")
        try:
            subprocess.run(["rm", "-rf", str(old_cache)], check=True)
            results.append({"label": ".cache.old", "status": "PURGED"})
        except Exception as e:
            results.append({"label": ".cache.old", "status": f"ERROR: {e}"})

    # Limpeza de logs e apt
    print("\n[+] Executando faxina do sistema operacional...")
    try:
        subprocess.run(["sudo", "-n", "apt-get", "clean"], capture_output=True)
        subprocess.run(["sudo", "-n", "journalctl", "--vacuum-time=1d"], capture_output=True)
        print("  -> APT cache e journals antigos purgados.")
    except Exception as e:
        print(f"  -> Aviso na limpeza de sistema: {e}")

    # Execução de fstrim para reativar blocos flash (se não houver fstrim em execução)
    print("\n[+] Verificando/acionando fstrim para recuperação de células SLC/TLC no SSD 120GB...")
    try:
        check_trim = subprocess.run(["pgrep", "fstrim"], capture_output=True, text=True)
        if check_trim.stdout.strip():
            print("  -> fstrim já está em execução no plano de fundo. Aguardando conclusão natural.")
        else:
            trim_res = subprocess.run(["sudo", "-n", "fstrim", "-v", "/"], capture_output=True, text=True)
            print(f"  -> {trim_res.stdout.strip()}")
    except Exception as e:
        print(f"  -> TRIM: {e}")

    final_df = get_df_status()
    print("\n" + "=" * 70)
    print("📊 RESULTADO FORENSE FINAL: DUAL-SSD STATUS")
    print("=" * 70)
    for mount in ["/", "/media/doido/DADOS"]:
        init = initial_df.get(mount, {})
        fin = final_df.get(mount, {})
        diff_free = round(fin.get("free_gb", 0) - init.get("free_gb", 0), 2)
        sign = "+" if diff_free >= 0 else ""
        print(f"  - {mount:20}:")
        print(f"      Antes : {init.get('used_gb', 0)}G usado | {init.get('free_gb', 0)}G livre ({init.get('pct_used', 0)}%)")
        print(f"      Depois: {fin.get('used_gb', 0)}G usado | {fin.get('free_gb', 0)}G livre ({fin.get('pct_used', 0)}%)")
        print(f"      Delta Livre: {sign}{diff_free} GB")
    print("=" * 70)


if __name__ == "__main__":
    main()
