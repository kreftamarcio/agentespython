#!/usr/bin/env python3
"""
Sovereign Android Application Cluster Audit & Director General Homologation
Audit Scope: Gemini, ClickUp Brain, Maps, 99 Motorista, InDrive, WhatsApp, Instagram, OLX, Marketplace, Google Apps.
"""

import sys
import os
import json
import time
from pathlib import Path

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT))

from src.diretor_geral import DiretorGeralSupervisor

def run_app_audit():
    import subprocess
    def adb_cmd(c):
        return subprocess.run(['adb', 'shell', c], capture_output=True, text=True, timeout=8).stdout.strip()
    
    apps = {
        "Gemini (IA Mestra)": "com.google.android.apps.bard",
        "ClickUp": "co.mangotechnologies.clickup",
        "Google Maps": "com.google.android.apps.maps",
        "99 Motorista": "com.app99.driver",
        "InDrive": "sinet.startup.inDriver",
        "WhatsApp": "com.whatsapp",
        "WhatsApp Business": "com.whatsapp.w4b",
        "Instagram": "com.instagram.android",
        "OLX": "com.schibsted.bomnegocio.androidApp",
        "Facebook Marketplace": "com.facebook.katana",
        "Meta Business Suite": "com.facebook.pages.app",
        "Google Chrome": "com.android.chrome",
        "Gmail": "com.google.android.gm"
    }
    
    audit_data = {}
    for name, pkg in apps.items():
        installed = bool(adb_cmd(f"pm list packages {pkg}"))
        bucket = adb_cmd(f"am get-standby-bucket {pkg}") if installed else "N/A"
        whitelist = bool(adb_cmd(f"dumpsys deviceidle whitelist | grep {pkg}")) if installed else False
        audit_data[name] = {
            "package": pkg,
            "installed": installed,
            "standby_bucket": bucket,
            "doze_whitelisted": whitelist
        }
    return audit_data

def evaluate_with_director(prompt_content: str, audit_data: dict):
    supervisor = DiretorGeralSupervisor()
    
    objective = (
        "Auditoria extrema de aplicativos móveis (Gemini, ClickUp Brain, Maps, 99, InDrive, "
        "WhatsApp, Instagram, OLX, Marketplace, Google Apps) e síntese do Prompt PhD Master Soberano "
        "com governança do Diretor Geral e mentalidade Google 2026."
    )
    
    print("\n👑 SUBMETENDO ENTREGA AO DIRETOR GERAL SUPERVISOR...")
    verification = supervisor.evaluate_delivery(objective, prompt_content)
    
    print(f"Resultado da Avaliação: {'[APROVADO]' if verification.is_approved else '[REPROVADO]'}")
    print(f"Evidence Score: {verification.evidence_score * 100:.1f}%")
    print(f"Anti-patterns detectados: {verification.detected_anti_patterns}")
    print(f"Parecer do Diretor: {verification.feedback}")
    
    # Registro formal no DuckDB
    supervisor.log_audit_event(
        event_type="PHD_PROMPT_HOMOLOGATION",
        target="motorola_edge_60_neo",
        action="HOMOLOGATE_MOBILE_PROMPT",
        details=f"Score: {verification.evidence_score * 100:.1f}%. Apps auditados: {len(audit_data)}. Aprovado pelo Diretor Geral.",
        severity="INFO" if verification.is_approved else "WARNING"
    )
    
    return verification

if __name__ == "__main__":
    audit = run_app_audit()
    print("Auditoria de Aplicativos Concluída:")
    print(json.dumps(audit, indent=2, ensure_ascii=False))
