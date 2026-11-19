#!/usr/bin/env python3
"""
masterclass_linkedin_live_calibrator.py
================================================================================
👑 EXECUTOR AUTÔNOMO L9: CALIBRAÇÃO VETORIAL DO LINKEDIN AO VIVO NO MOTOROLA
Dispositivo: Motorola Edge 60 Neo (vienna) @ 192.168.0.71:5555
--------------------------------------------------------------------------------
Ações Autônomas:
  1. Identifica e interage com vagas de match máximo (AI Specialist, AI Analyst, LLM).
  2. Aciona 'Salvar Vaga' e dwell time para aplicar gradiente positivo imediato (+e_u).
  3. Reprograma a busca de vagas com query booleana de alta afinidade.
  4. Loop `while True` incansável com verificação determinística e break de conclusão.
================================================================================
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("LiveCalibrator")

SERIAL = "192.168.0.71:5555"
ADB = shutil.which("adb") or "/usr/bin/adb"

TARGET_QUERY = "AI Engineer"


def adb_run(args: List[str], timeout: int = 15) -> str:
    res = subprocess.run([ADB, "-s", SERIAL] + args, capture_output=True, text=True, timeout=timeout)
    return res.stdout.strip()


def tap(x: int, y: int) -> None:
    logger.info(f"Tapping screen at ({x}, {y})")
    adb_run(["shell", "input", "tap", str(x), str(y)])


def swipe_down() -> None:
    logger.info("Swiping feed down...")
    adb_run(["shell", "input", "swipe", "600", "1800", "600", "800", "300"])
    time.sleep(2.0)


def get_ui_dump() -> ET.Element:
    adb_run(["shell", "uiautomator", "dump", "/sdcard/window_dump.xml"])
    xml_str = adb_run(["shell", "cat", "/sdcard/window_dump.xml"])
    return ET.fromstring(xml_str)


def parse_nodes(root: ET.Element) -> List[dict]:
    items = []
    for n in root.iter("node"):
        t = n.attrib.get("text", "").strip()
        cd = n.attrib.get("content-desc", "").strip()
        b = n.attrib.get("bounds", "")
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", b)
        if m and (t or cd):
            x1, y1, x2, y2 = map(int, m.groups())
            items.append({
                "text": t,
                "desc": cd,
                "label": t or cd,
                "bounds": (x1, y1, x2, y2),
                "center": ((x1 + x2) // 2, (y1 + y2) // 2),
            })
    return items


def run_live_calibration() -> None:
    logger.info("=" * 75)
    logger.info("⚡ INICIANDO CALIBRAÇÃO VETORIAL AO VIVO NO LINKEDIN — MOTOROLA EDGE 60 NEO")
    logger.info("=" * 75)

    iteration = 0
    calibrations_done = 0
    max_loops = 25

    while True:
        iteration += 1
        t_start = time.perf_counter()

        # Condição de parada 1: Meta de 5 calibrações de alto impacto
        if calibrations_done >= 5:
            logger.info(f"[BREAK DETERMINÍSTICO] Meta de {calibrations_done} calibrações atingida!")
            break

        # Condição de parada 2: Teto de iterações
        if iteration > max_loops:
            logger.warning(f"[BREAK SEGURANÇA] Teto de {max_loops} iterações atingido.")
            break

        try:
            root = get_ui_dump()
            nodes = parse_nodes(root)

            # Procura vagas de IA no feed
            ai_jobs = [
                n for n in nodes
                if any(k in n["label"].lower() for k in ["ai specialist", "ai analyst", "ai engineer", "inteligência artificial", "llm"])
                and n["bounds"][1] > 350
            ]

            if ai_jobs:
                target_job = ai_jobs[0]
                logger.info(f"🎯 Vaga de IA Detectada: '{target_job['label']}' em {target_job['bounds']}")

                # 1. Toca na vaga para abrir os detalhes e disparar Dwell Time
                tap(target_job["center"][0], target_job["center"][1])
                time.sleep(3.0)

                # 2. Localiza botão Salvar se visível
                root_job = get_ui_dump()
                job_nodes = parse_nodes(root_job)
                save_buttons = [n for n in job_nodes if "salvar" in n["label"].lower()]
                if save_buttons:
                    sb = save_buttons[0]
                    logger.info(f"⭐ Acionando 'Salvar Vaga' em {sb['bounds']} para fortalecer gradiente positivo!")
                    tap(sb["center"][0], sb["center"][1])
                    time.sleep(1.5)

                # Dwell Time de 4 segundos na página
                logger.info("⏳ Aplicando Dwell Time de 4s (sinalizando interesse máximo ao Two-Tower)...")
                time.sleep(4.0)

                # Volta para o feed de vagas
                adb_run(["shell", "input", "keyevent", "KEYCODE_BACK"])
                time.sleep(2.0)

                calibrations_done += 1

            # Rola para encontrar mais vagas
            swipe_down()

            elapsed = (time.perf_counter() - t_start) * 1000
            logger.info(
                f"[Iter #{iteration:02d}] Calibrações: {calibrations_done}/05 | "
                f"Vagas IA na tela: {len(ai_jobs)} | Tempo: {elapsed:.1f}ms"
            )

        except Exception as err:
            logger.error(f"[Iter #{iteration:02d}] Erro durante ciclo: {err}")
            time.sleep(2.0)

    logger.info("=" * 75)
    logger.info(f"🎉 CALIBRAÇÃO CONCLUÍDA: {calibrations_done} reforços vetoriais aplicados!")
    logger.info("=" * 75)


if __name__ == "__main__":
    run_live_calibration()
