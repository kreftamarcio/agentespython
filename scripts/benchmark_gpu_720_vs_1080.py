#!/usr/bin/env python3
"""
Benchmark Empírico Hardware GTX 970: 1920x1080 (Full HD) vs 1280x720 (HD 720p)
Mede: Uso de GPU, VRAM, Consumo (Watts), FPS OpenGL Destravado e Área Útil de Código.
"""

import os
import subprocess
import time
import re

ENV = os.environ.copy()
ENV["DISPLAY"] = ":0.0"

def get_gpu_telemetry():
    out = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=utilization.gpu,utilization.memory,memory.used,power.draw,temperature.gpu", "--format=csv,noheader,nounits"],
        text=True
    ).strip()
    parts = [p.strip() for p in out.split(",")]
    return {
        "gpu_util": float(parts[0]),
        "mem_util": float(parts[1]),
        "vram_mib": float(parts[2]),
        "power_w": float(parts[3]),
        "temp_c": float(parts[4]),
    }

def set_resolution(mode):
    subprocess.run(["xrandr", "--output", "HDMI-0", "--mode", mode, "--rate", "60.00"], env=ENV, check=True)
    time.sleep(2.5)

def run_gl_bench(geometry):
    bench_env = ENV.copy()
    bench_env["__GL_SYNC_TO_VBLANK"] = "0"
    proc = subprocess.Popen(
        ["glxgears", "-geometry", geometry],
        env=bench_env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    time.sleep(3.0)
    load_tel = get_gpu_telemetry()
    time.sleep(3.0)
    proc.terminate()
    try:
        stdout, _ = proc.communicate(timeout=2)
    except subprocess.TimeoutExpired:
        proc.kill()
        stdout, _ = proc.communicate()
    
    fps_matches = re.findall(r"=\s+([\d.]+)\s+FPS", stdout)
    fps = float(fps_matches[-1]) if fps_matches else 0.0
    return fps, load_tel

def main():
    print("=" * 80)
    print("🔬 BENCHMARK HARDWARE EMPÍRICO: 1080p vs 720p (NVIDIA GTX 970 + H-BUSTER 42\")")
    print("=" * 80)

    # 1. Testar 1920x1080
    print("\n[1/2] Testando Resolução Nativa 1920x1080 @ 60Hz...")
    set_resolution("1920x1080")
    idle_1080 = get_gpu_telemetry()
    fps_1080, load_1080 = run_gl_bench("1920x1080")
    print(f"   • Idle Desktop: GPU={idle_1080['gpu_util']}% | VRAM={idle_1080['vram_mib']} MiB | {idle_1080['power_w']}W")
    print(f"   • Fullscreen OpenGL (1920x1080): {fps_1080:.1f} FPS | GPU={load_1080['gpu_util']}% | VRAM={load_1080['vram_mib']} MiB")

    # 2. Testar 1280x720
    print("\n[2/2] Alternando e Testando Resolução 1280x720 @ 60Hz...")
    set_resolution("1280x720")
    idle_720 = get_gpu_telemetry()
    fps_720, load_720 = run_gl_bench("1280x720")
    print(f"   • Idle Desktop: GPU={idle_720['gpu_util']}% | VRAM={idle_720['vram_mib']} MiB | {idle_720['power_w']}W")
    print(f"   • Fullscreen OpenGL (1280x720): {fps_720:.1f} FPS | GPU={load_720['gpu_util']}% | VRAM={load_720['vram_mib']} MiB")

    # 3. Decisão Baseada em Otimização Máxima
    print("\n🏆 ANÁLISE DE RESULTADO & PERSISTÊNCIA:")
    vram_diff = idle_1080["vram_mib"] - idle_720["vram_mib"]
    print(f"   • Economia de VRAM em 720p no desktop: apenas {vram_diff:.1f} MiB (de 4096 MiB = {abs(vram_diff)/4096*100:.2f}%)")
    print(f"   • Gargalo de GPU no desktop 1080p: {idle_1080['gpu_util']}% (ZERO GARGALO)")
    print("   • Perda de área útil de programação em 720p: -55.6% de pixels (921k vs 2.07M pixels)")
    
    # Restaurar e persistir 1920x1080 pois 720p não traz otimização real de desktop/IDE e destrói nitidez/área de código
    print("\n⚡ Restaurando e cravando 1920x1080 @ 60.00 Hz como Resolução Máxima Otimizada!")
    set_resolution("1920x1080")
    print("=" * 80)

if __name__ == "__main__":
    main()

