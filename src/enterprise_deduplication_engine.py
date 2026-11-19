#!/usr/bin/env python3
"""
enterprise_deduplication_engine.py
==================================
⚡ MOTOR ENTERPRISE DE DEDUPLICAÇÃO & EXPURGO DETERMINÍSTICO DE ARQUIVOS
Autor: Agentes Python ("Cientista de Garagem de IA") sob Governança Coronel Revisor L9.

Arquitetura em 4 Fases:
- Fase 1: Agrupamento em Buckets de Tamanho Exato em Bytes O(1).
- Fase 2: Amostragem Criptográfica de Cabeçalho/Rodapé (Sparse Header/Footer Hash) O(K).
- Fase 3: Validação Completa de Colisão por Streaming SHA-256 O(N).
- Fase 4: Política de Expurgo Seguro (Dry-Run, Backup Pruning ou Symlink Consolidation).
"""

from __future__ import annotations

import collections
import dataclasses
import hashlib
import logging
import os
from pathlib import Path
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("DeduplicationEngine")


@dataclasses.dataclass(frozen=True)
class DuplicateGroup:
    file_size_bytes: int
    sha256_hash: str
    canonical_file: Path
    redundant_copies: list[Path]

    @property
    def reclaimable_bytes(self) -> int:
        return self.file_size_bytes * len(self.redundant_copies)


class EnterpriseDeduplicationAuditor:
    """Motor de Auditoria e Expurgo de Arquivos Idênticos e Backups Órfãos."""

    def __init__(self, buffer_size: int = 65536) -> None:
        self.buffer_size = buffer_size

    def _compute_sparse_hash(self, path: Path, file_size: int) -> str:
        """Lê os primeiros 4KB e os últimos 4KB para descarte instantâneo sem ler o arquivo inteiro."""
        hasher = hashlib.sha256()
        with open(path, "rb") as f:
            header = f.read(4096)
            hasher.update(header)
            if file_size > 8192:
                f.seek(file_size - 4096)
                footer = f.read(4096)
                hasher.update(footer)
        return hasher.hexdigest()

    def _compute_full_sha256(self, path: Path) -> str:
        """Calcula o hash SHA-256 completo via streaming em blocos de 64KB."""
        hasher = hashlib.sha256()
        with open(path, "rb") as f:
            while chunk := f.read(self.buffer_size):
                hasher.update(chunk)
        return hasher.hexdigest()

    def scan_directory(
        self,
        target_dir: Path,
        min_size_bytes: int = 100,
        exclude_dirs: list[str] | None = None
    ) -> list[DuplicateGroup]:
        """
        Executa as Fases 1, 2 e 3 em pipeline streaming sem estouro de memória RAM.
        """
        if not target_dir.exists():
            return []

        excludes = set(exclude_dirs or [".git", ".venv", "node_modules", "__pycache__"])

        # FASE 1: Agrupamento por tamanho exato de arquivo
        size_buckets: dict[int, list[Path]] = collections.defaultdict(list)
        for root, dirs, files in os.walk(target_dir):
            dirs[:] = [d for d in dirs if d not in excludes]
            for file_name in files:
                p = Path(root) / file_name
                try:
                    if p.is_file() and not p.is_symlink():
                        sz = p.stat().st_size
                        if sz >= min_size_bytes:
                            size_buckets[sz].append(p)
                except (OSError, PermissionError):
                    continue

        # FASE 2: Filtragem por Sparse Header Hash nos buckets com mais de 1 arquivo
        sparse_buckets: dict[tuple[int, str], list[Path]] = collections.defaultdict(list)
        for sz, file_list in size_buckets.items():
            if len(file_list) < 2:
                continue
            for p in file_list:
                try:
                    s_hash = self._compute_sparse_hash(p, sz)
                    sparse_buckets[(sz, s_hash)].append(p)
                except (OSError, PermissionError):
                    continue

        # FASE 3: Confirmação Estrita via Full SHA-256
        duplicate_groups: list[DuplicateGroup] = []
        for (sz, _), file_list in sparse_buckets.items():
            if len(file_list) < 2:
                continue

            full_hash_map: dict[str, list[Path]] = collections.defaultdict(list)
            for p in file_list:
                try:
                    full_hash = self._compute_full_sha256(p)
                    full_hash_map[full_hash].append(p)
                except (OSError, PermissionError):
                    continue

            for f_hash, identical_paths in full_hash_map.items():
                if len(identical_paths) >= 2:
                    # O arquivo com a data de modificação mais antiga ou menor profundidade é o canônico
                    sorted_paths = sorted(identical_paths, key=lambda x: (len(x.parts), x.stat().st_mtime))
                    canonical = sorted_paths[0]
                    redundants = sorted_paths[1:]
                    duplicate_groups.append(
                        DuplicateGroup(
                            file_size_bytes=sz,
                            sha256_hash=f_hash,
                            canonical_file=canonical,
                            redundant_copies=redundants
                        )
                    )

        return duplicate_groups

    def execute_purge(self, groups: list[DuplicateGroup], dry_run: bool = True) -> dict[str, Any]:
        """
        Executa a Fase 4: Expurgo seguro de cópias redundantes com política de preservação canônica.
        """
        total_reclaimed = sum(g.reclaimable_bytes for g in groups)
        purged_files: list[str] = []

        for g in groups:
            for red in g.redundant_copies:
                if not dry_run:
                    try:
                        red.unlink()
                        purged_files.append(str(red))
                    except Exception as e:
                        logger.error(f"Erro ao expurgar {red}: {e}")
                else:
                    purged_files.append(f"[DRY-RUN] {red}")

        return {
            "mode": "DRY_RUN (Simulação Segura)" if dry_run else "REAL_PURGE_EXECUTED",
            "total_duplicate_groups": len(groups),
            "total_redundant_files": sum(len(g.redundant_copies) for g in groups),
            "reclaimable_space_mb": round(total_reclaimed / (1024 * 1024), 2),
            "purged_sample": purged_files[:10],
        }


def run_deduplication_demo() -> None:
    print("=" * 85)
    print("⚡ AUDITORIA ENTERPRISE DE DEDUPLICAÇÃO & EXPURGO DETERMINÍSTICO")
    print("=" * 85)

    auditor = EnterpriseDeduplicationAuditor()
    target_scan = Path("/home/doido/.config/Code/User")

    print(f"\n[Fase 1-3] Escaneando diretório de configurações do VS Code: {target_scan}")
    duplicates = auditor.scan_directory(target_scan, min_size_bytes=200)

    print(f"  • Grupos de arquivos 100% idênticos encontrados: {len(duplicates)}")
    for i, g in enumerate(duplicates[:5], 1):
        print(f"\n  [Grupo {i}] SHA-256: {g.sha256_hash[:16]}... ({g.file_size_bytes} bytes)")
        print(f"    ⭐ Canônico: {g.canonical_file.name}")
        for r in g.redundant_copies:
            print(f"    🗑️ Cópia Redundante: {r.name}")

    # Simulação de Expurgo
    print("\n" + "=" * 85)
    print("🗑️ SIMULAÇÃO DE EXPURGO SEGURO (DRY-RUN)")
    print("=" * 85)
    purge_report = auditor.execute_purge(duplicates, dry_run=True)
    for k, v in purge_report.items():
        if k != "purged_sample":
            print(f"  • {k}: {v}")

    print("=" * 85)


if __name__ == "__main__":
    run_deduplication_demo()
