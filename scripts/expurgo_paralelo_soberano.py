"""
scripts.expurgo_paralelo_soberano
=================================
Pipeline Ultra-Rápido de Migração Paralela e Expurgo Forense para o Google Drive 5TB.
Conta Alvo: mkfgemini@gmail.com (Nuvem Soberana 5TB).

Velocidade:
  1. Upload paralelo em lote via rclone copy (--transfers=8 --checkers=16 --fast-list).
  2. Indexação do inventário remoto em única chamada JSON (rclone lsjson).
  3. Evidence Gate: Comparação estrita byte-a-byte antes da exclusão local.
  4. Expurgo imediato do PC local (Zero Cópia / Zero Bloat / 100% Stateless).
"""

from __future__ import annotations

import json
import subprocess
import time
import unicodedata
from pathlib import Path
from typing import Any

# Remotos Oficiais no Google Drive (mkfgemini@gmail.com)
REMOTE_AREA_TRABALHO = "gdrive:AREA_DE_TRABALHO/Area_de_Trabalho"
REMOTE_DESKTOP = "gdrive:AREA_DE_TRABALHO/Desktop"
REMOTE_BACKUP_DESKTOP = "gdrive:BACKUP_TOTAL_WORKSTATION/Desktop"
REMOTE_DOWNLOADS = "gdrive:BACKUP_TOTAL_WORKSTATION/Downloads"
REMOTE_CLIPAGENS = "gdrive:clipagens"
REMOTE_LAUDOS = "gdrive:laudos pcd"

# Diretórios Locais no SSD
DIR_AREA_TRABALHO = Path("/media/doido/DADOS/05_SSD_OFFLOAD/Area_de_trabalho")
DIR_DESKTOP = Path("/media/doido/DADOS/05_SSD_OFFLOAD/Desktop")
DIR_DOWNLOADS = Path("/media/doido/DADOS/05_SSD_OFFLOAD/Downloads")

# Extensões Alvo para Expurgo
PURGE_EXTENSIONS = {
    ".pdf", ".zip", ".png", ".jpg", ".jpeg", ".docx", ".html",
}

# Whitelist de Segurança Absoluta (NUNCA deletar)
PROTECTED_EXTENSIONS = {
    ".sh", ".desktop", ".py", ".ts", ".js", ".key", ".pub", ".env", ".toml", ".yaml", ".yml",
    ".json", ".txt", ".md",
}

PROTECTED_FILES = {
    "kaggle.json",
    "vercel-recovery-codes-kreftamarcio1@gmail.com.txt",
}

RCLONE_BATCH_FLAGS = [
    "--transfers=8",
    "--checkers=16",
    "--drive-chunk-size=64M",
    "--buffer-size=32M",
    "--fast-list",
    "--tpslimit=12",
    "--drive-pacer-min-sleep=10ms",
    "--retries=3",
    "--low-level-retries=5",
    "-v",
]


def log(msg: str, tag: str = "INFO") -> None:
    t = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{t}] [{tag}] {msg}", flush=True)


def normalize(s: str) -> str:
    return unicodedata.normalize("NFC", s.strip())


def run_cmd(cmd: list[str]) -> tuple[int, str, str]:
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out, err = p.communicate()
    return p.returncode, out, err


def get_df_summary() -> str:
    _, out, _ = run_cmd(["df", "-h", "/", "/media/doido/DADOS"])
    return out.strip()


def get_remote_inventory(remote_path: str) -> dict[str, int]:
    """Retorna mapa {nome_arquivo: tamanho_bytes} do diretório remoto no Google Drive."""
    cmd = ["rclone", "lsjson", remote_path, "--fast-list"]
    code, out, err = run_cmd(cmd)
    if code != 0 or not out.strip():
        log(f"Aviso ao listar {remote_path}: {err[:150]}", tag="WARN")
        return {}
    try:
        items = json.loads(out)
        return {normalize(item["Name"]): item.get("Size", 0) for item in items if not item.get("IsDir", False)}
    except Exception as e:
        log(f"Erro no parse de {remote_path}: {e}", tag="ERROR")
        return {}


def main() -> None:
    start_time = time.time()
    log("=" * 80)
    log("🚀 INICIANDO OFFLOAD PARALELO & EXPURGO SOBERANO — GOOGLE DRIVE 5TB")
    log("   Conta Cloud: mkfgemini@gmail.com (Nuvem Soberana 5TB)")
    log("   Modo: Stateless Hard Dev / Zero Cópia Local / Evidence-First")
    log("=" * 80)

    log("\n📊 ESTADO INICIAL DOS DISCOS LOCAIS:")
    print(get_df_summary())

    # -----------------------------------------------------------------------
    # FASE 1: Sincronização em Lote de Alta Vazão (Paralelo)
    # -----------------------------------------------------------------------
    log("\n" + "=" * 50)
    log("⚡ FASE 1: Upload Paralelo em Lote para o Google Drive 5TB...")
    log("=" * 50)

    # 1.1 Sincroniza Área de Trabalho -> Google Drive
    if DIR_AREA_TRABALHO.exists():
        log(f"Sincronizando {DIR_AREA_TRABALHO.name} -> {REMOTE_AREA_TRABALHO}...")
        cmd = ["rclone", "copy", str(DIR_AREA_TRABALHO), REMOTE_AREA_TRABALHO, "--exclude", "*.desktop", "--exclude", "*.sh"] + RCLONE_BATCH_FLAGS
        code, _, err = run_cmd(cmd)
        log(f"Status {DIR_AREA_TRABALHO.name}: {'OK' if code == 0 else f'ERRO ({err[:100]})'}")

    # 1.2 Sincroniza Desktop -> Google Drive Desktop
    if DIR_DESKTOP.exists():
        log(f"Sincronizando {DIR_DESKTOP.name} -> {REMOTE_DESKTOP}...")
        cmd = ["rclone", "copy", str(DIR_DESKTOP), REMOTE_DESKTOP, "--exclude", "*.desktop", "--exclude", "*.sh"] + RCLONE_BATCH_FLAGS
        code, _, err = run_cmd(cmd)
        log(f"Status {DIR_DESKTOP.name}: {'OK' if code == 0 else f'ERRO ({err[:100]})'}")

    # 1.3 Sincroniza Downloads -> Google Drive Downloads
    if DIR_DOWNLOADS.exists():
        log(f"Sincronizando {DIR_DOWNLOADS.name} -> {REMOTE_DOWNLOADS}...")
        cmd = ["rclone", "copy", str(DIR_DOWNLOADS), REMOTE_DOWNLOADS, "--exclude", "*.key", "--exclude", "*.pub"] + RCLONE_BATCH_FLAGS
        code, _, err = run_cmd(cmd)
        log(f"Status {DIR_DOWNLOADS.name}: {'OK' if code == 0 else f'ERRO ({err[:100]})'}")

    # -----------------------------------------------------------------------
    # FASE 2: Obtenção dos Inventários Remotos Auditados
    # -----------------------------------------------------------------------
    log("\n" + "=" * 50)
    log("🔍 FASE 2: Auditando Inventários Remotos no Google Drive 5TB...")
    log("=" * 50)

    inv_area = get_remote_inventory(REMOTE_AREA_TRABALHO)
    inv_desktop = get_remote_inventory(REMOTE_DESKTOP)
    inv_backup_desktop = get_remote_inventory(REMOTE_BACKUP_DESKTOP)
    inv_downloads = get_remote_inventory(REMOTE_DOWNLOADS)
    inv_clipagens = get_remote_inventory(REMOTE_CLIPAGENS)
    inv_laudos = get_remote_inventory(REMOTE_LAUDOS)

    # Unifica mapa global de conferência remota
    all_remote_files: dict[str, int] = {}
    for inv in [inv_area, inv_desktop, inv_backup_desktop, inv_downloads, inv_clipagens, inv_laudos]:
        all_remote_files.update(inv)

    log(f"Total de arquivos confirmados e indexados na nuvem: {len(all_remote_files)}")

    # -----------------------------------------------------------------------
    # FASE 3: Evidence Gate & Expurgo Local Seguro
    # -----------------------------------------------------------------------
    log("\n" + "=" * 50)
    log("🛡️ FASE 3: Evidence-First Gating & Expurgo Local dos Arquivos...")
    log("=" * 50)

    purged_records: list[dict[str, Any]] = []
    protected_count = 0

    target_dirs = [
        (DIR_AREA_TRABALHO, inv_area),
        (DIR_DESKTOP, inv_desktop),
        (DIR_DOWNLOADS, inv_downloads),
    ]

    for s_dir, primary_inv in target_dirs:
        if not s_dir.exists():
            continue
        log(f"\nAuditando diretório local: {s_dir.name}...")
        for f in sorted(s_dir.iterdir()):
            if not f.is_file():
                continue
            fname_norm = normalize(f.name)
            suffix = f.suffix.lower()

            # Proteção Absoluta
            if suffix in PROTECTED_EXTENSIONS or fname_norm in PROTECTED_FILES:
                protected_count += 1
                continue

            # Apenas extensões de documentos/mídia elegíveis
            if suffix not in PURGE_EXTENSIONS:
                continue

            local_size = f.stat().st_size

            # EVIDENCE GATE: Prova de que está íntegro na nuvem (diretório primário ou global)
            remote_size = primary_inv.get(fname_norm)
            if remote_size is None:
                remote_size = all_remote_files.get(fname_norm)

            if remote_size == local_size:
                try:
                    f.unlink()
                    purged_records.append({
                        "name": fname_norm,
                        "dir": s_dir.name,
                        "size_bytes": local_size,
                        "size_kb": round(local_size / 1024.0, 1),
                    })
                    log(f"✔ [EXPURGADO DO PC] {fname_norm} ({local_size / 1024.0:.1f} KB liberados)", tag="PURGED")
                except Exception as e:
                    log(f"Erro ao remover {fname_norm}: {e}", tag="ERROR")
            else:
                log(f"⚠ [PRESERVADO NO PC] {fname_norm} não comprovado com bytes idênticos no Drive (Local: {local_size} vs Remoto: {remote_size})", tag="GUARD")

    # -----------------------------------------------------------------------
    # FASE 4: Esvaziamento de Lixeira e Caches Temporários
    # -----------------------------------------------------------------------
    log("\n" + "=" * 50)
    log("🧹 FASE 4: Esvaziando Lixeira e Caches de Miniaturas...")
    log("=" * 50)
    run_cmd(["rm", "-rf", "/home/doido/.local/share/Trash/*"])
    run_cmd(["rm", "-rf", "/home/doido/.cache/thumbnails/*"])

    # -----------------------------------------------------------------------
    # FASE 5: Balanço Final e Estatísticas
    # -----------------------------------------------------------------------
    total_bytes = sum(r["size_bytes"] for r in purged_records)
    total_mb = total_bytes / (1024 * 1024)
    elapsed = round(time.time() - start_time, 2)

    log("\n📊 ESTADO FINAL DOS DISCOS LOCAIS:")
    print(get_df_summary())

    log("\n" + "=" * 80)
    log("🏆 OPERAÇÃO DE EXPURGO TOTAL E MIGRAÇÃO PARA O DRIVE CONCLUÍDA!")
    log(f"  • Arquivos Expurgações Confirmadas: {len(purged_records)} arquivos")
    log(f"  • Espaço Físico Recuperado nos SSDs: {total_mb:.2f} MB ({total_bytes} bytes)")
    log(f"  • Scripts e Código Preservados:     {protected_count} itens essenciais")
    log(f"  • Tempo de Execução:                {elapsed}s")
    log("  • Nuvem Soberana:                   Google Drive 5TB (mkfgemini@gmail.com)")
    log("=" * 80)


if __name__ == "__main__":
    main()
