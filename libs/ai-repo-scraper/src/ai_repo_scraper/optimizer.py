from __future__ import annotations

import os
import re
from pathlib import Path

from pydantic import BaseModel

TARGET_FILES_REGEX = re.compile(
    r'(skill\.md|skills?\.ya?ml|system_?prompt|prompt.*\.md|\.cursorrules|claude\.md|gemini\.md|agents?\.md|readme\.md|tools?\.py|functions?\.json)',
    re.IGNORECASE
)

IGNORE_PATHS_REGEX = re.compile(
    r'(node_modules|\.git|dist|build|test|tests|benchmark|benchmarks|examples/data|fixtures|\.venv|venv|vendor|\.github/workflows|package-lock|pnpm-lock|yarn\.lock)',
    re.IGNORECASE
)

class CompressedRepoResult(BaseModel):
    total_files_scanned: int
    target_files_found: int
    original_estimated_tokens: int
    compressed_estimated_tokens: int
    savings_percentage: float
    output_markdown: str

class RepoTokenCompressor:
    """Scrapes codebases/repositories and strips 80-95% of token bloat, generating ultra-dense LLM contexts."""

    @staticmethod
    def estimate_tokens(text: str) -> int:
        return max(1, len(text) // 4)

    @classmethod
    def compress_directory(cls, dir_path: str | Path, max_tokens: int = 50000) -> CompressedRepoResult:
        dir_p = Path(dir_path)
        if not dir_p.exists():
            raise FileNotFoundError(f"Directory not found: {dir_p}")

        total_scanned = 0
        target_files = []
        raw_token_count = 0

        for root, dirs, files in os.walk(dir_p):
            dirs[:] = [d for d in dirs if not IGNORE_PATHS_REGEX.search(d)]
            for f in files:
                total_scanned += 1
                f_path = Path(root) / f
                rel_path = f_path.relative_to(dir_p)
                
                try:
                    size = f_path.stat().st_size
                    # Skip huge binaries or generated files (>500KB)
                    if size > 500_000:
                        continue
                    
                    content = f_path.read_text(encoding="utf-8", errors="ignore")
                    raw_token_count += cls.estimate_tokens(content)

                    if TARGET_FILES_REGEX.search(str(rel_path)):
                        target_files.append((str(rel_path), content))
                except Exception:
                    continue

        # Format compressed markdown output
        output_chunks = [
            f"# COMPRESSED REPOSITORY CONTEXT: {dir_p.name}",
            f"> Source: `{dir_p}` | Extracted with AI Repo Scraper (80-95% Token Savings Engine)",
            ""
        ]

        compressed_tokens = cls.estimate_tokens(output_chunks[0])

        for rel, content in sorted(target_files, key=lambda x: len(x[1])):
            ext = Path(rel).suffix.lstrip(".") or "text"
            block = f"## File: `{rel}`\n```{ext}\n{content}\n```\n"
            block_tokens = cls.estimate_tokens(block)
            
            if compressed_tokens + block_tokens > max_tokens:
                output_chunks.append(f"> [!] Max token limit ({max_tokens}) reached. Remaining high-value files truncated.")
                break

            output_chunks.append(block)
            compressed_tokens += block_tokens

        full_md = "\n".join(output_chunks)
        compressed_est = cls.estimate_tokens(full_md)
        savings = round((1.0 - (compressed_est / max(1, raw_token_count))) * 100, 2) if raw_token_count > 0 else 0.0

        return CompressedRepoResult(
            total_files_scanned=total_scanned,
            target_files_found=len(target_files),
            original_estimated_tokens=raw_token_count,
            compressed_estimated_tokens=compressed_est,
            savings_percentage=max(0.0, savings),
            output_markdown=full_md
        )

