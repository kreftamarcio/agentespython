---
name: dwipe
description: Essência otimizada do repositório joedefen/dwipe para raciocínio ágil com Google Gemini / Antigravity com economia de tokens.
---

# DWIPE - Extrato de Engenharia de IA

> **Token Economy Metrics:**
> - Tokens Brutos Originais: ~10,720
> - Tokens Compactados Otimizados: ~3,032
> - Redução de Tokens: **71.7% economizados**
> - Otimizado para: Google Gemini Pro & Antigravity IDE

---

## Arquivo de Referência: `README.md`

# dwipe
`dwipe` is a tool to wipe disks and partitions for Linux to help secure your data. `dwipe` aims to reduce mistakes by providing ample information about your devices during selection.

### Quick Comparison

| Feature | dwipe | nwipe | shred | dd |
|---------|-------|-------|-------|-----|
| Firmware wipes (SATA/NVMe secure erase) | ✓ | ✗ | ✗ | ✗ |
| Software wipes (Zero, Pseudo Random) | ✓ | ✓ | ✓ | ✗ |
| Interactive TUI | ✓ | ✓ | ✗ | ✗ |
| Multiple simultaneous wipes | ✓ | ✗ | ✗ | ✗ |
| Persistent wipe state | ✓ | ✗ | ✗ | ✗ |
| Hot-swap detection / release | ✓ | ✗ | ✗ | ✗ |
| Device/partition blocking | ✓ | ✗ | ✗ | ✗ |
| Resume interrupted software wipes | ✓ | ✗ | ✗ | ✗ |
| Wipe operation logging | ✓ | ✗ | ✗ | ✗ |
| Mount & LUKS/LVM/RAID/swap detection | ✓ | ✓ | ✗ | ✗ |
| Fast Statistical sampling verification | ✓ | ✗ | ✗ | ✗ |
| Certified destruction (DoD/Gutmann standards, full verification, certificates) | ✗ | ✓ | ✗ | ✗ |

> * **Firmware wipes (SATA/NVMe) are the most complete and fastest**: Hardware-accelerated erase operates at controller level (seconds to minutes), clears all drive mappings, but requires whole-device erase with no progress reporting or visible verification.
> * **Software wipes with one-pass zeros are sufficient**: Modern drives (post-2001) are reliably wiped with a single pass of zeros (NIST SP 800-88). Multi-pass modes are available for additional confidence but provide no additional security guarantee.
> * **Verification uses intelligent statistical sampling**: Even 1% verification samples across the entire disk via 100 sections, providing comprehensive coverage without full sequential read.

## Marquee Features

* **Interactive TUI with hot-swap detection** - Real-time device list updates as storage changes, newly added devices marked with **^**
* **Hardware-accelerated firmware wipes** - Full support for firmware-level secure erase operations (NVMe Sanitize/Format, SATA ATA Security Erase) that complete in seconds to minutes instead of hours
* **Multiple simultaneous wipes** - Start wipes on multiple devices at once with individual progress tracking and completion states
* **Persistent state tracking** - Wipe status survives reboots; partially wiped and completed states persist on the device (can resume wipes across power cycles)
* **Smart device identification** - Uses UUID/PARTUUID/serial numbers for stable device tracking across reconnections
* **Safety protections** - Prevents wiping mounted or in-use devices (including LUKS/LVM/RAID containers and swap), detects overlapping wipes, supports device blocking, inline confirmation prompts
* **Intelligent verification with statistical sampling** - Fast verification that covers entire disk even at low percentages (1% verification samples from all 100 disk sections)
* **Direct I/O to disk** - Fast and efficient wiping that avoids page cache pollution with automatic slowdown/stall detection and graceful abort
* **Multiple color themes** - Terminal color themes designed for readability with context-sensitive visual feedback (mounted devices dimmed, active wipes bright)
* **Wipe history with logging** - Detailed wipe history viewer shows timestamps, filesystems, labels, and completion percentages with persistent records

## Requirements
- **Linux operating system** (uses `/dev/`, `/sys/`, `/proc/` interfaces)
- **Python 3.10 or higher**
- **Root/sudo privileges** (automatically requested when you run the tool)
- **lsblk utility** (usually pre-installed on most Linux distributions)
- **nvme-cli** - For NVMe operations (Sanitize/Format detection)
- **hdparm** - For SATA operations (ATA Security Erase detection)

**Optional (for clipboard copy in history screen):**
- **xclip** or **xsel** - For X11 clipboard (`apt install xclip` or `xsel`)
- **wl-clipboard** - For Wayland clipboard (`apt install wl-clipboard`)
- SSH sessions use OSC 52 terminal escape (no extra packages needed)

## Installation

* **Recommended (using pipx):** `pipx install dwipe`
* **Verify installation:** `dwipe --help`
* **Uninstall:** `pipx uninstall dwipe`

## Quick Start (please READ THIS, at least)
1. Install `dwipe`
1. Run `dwipe` from a terminal (`sudo` will be requested automatically)
1. Observe the context-sensitive help on the first line
1. Navigate with arrow keys or vi-like keys (j/k)
1. Press **?** for full help screen
1. **When you press `w` to wipe a drive,** you must type the abbreviation (e.g., `Rand`, `Zero`, `Crypto`); wipes are presented from least to most recommended, and the last one is marked with `*`. Normally, pick the last choice, but ...
1. **Drives and the OS often lie about drive type.** Outwit them both:
    * For spinning HDDs, **always** use `Rand` or `Zero` (interruptible, shows progress).
    * For SSDs, **always** use firmware wipes if available (faster, reaches hidden blocks).
1. **If a drive is 'Frozen'**, suspend your system briefly and resume; `dwipe` auto-detects the resume and rescans. Or press `r` to rescan manually. The drive should come back unfrozen.
1. **If a drive is 'Locked'**, you must unlock it manually (see "Unlock Locked Device" section below). If `dwipe` locked it, the password is `NULL`; otherwise use the password that locked it.
1. **Hot-swap workflow for SATA drives**: `DEL` to detach, physically swap drives, then `r` to rescan (if needed).

## Features

`dwipe` provides comprehensive disk wiping capabilities with safety features:

* **Smart device display** - Shows disks and partitions with labels, sizes, types, and vendor/model information to help identify devices correctly
* **Safety protections** - Prevents wiping mounted or in-use devices (including LUKS/LVM/RAID containers and swap), detects overlapping wipes, supports manual disk blocking
* **Hot-swap detection** - Updates the device list when storage changes; newly added devices are marked with **^** to make them easy to spot
* **Multiple simultaneous wipes** - Start wipes on multiple devices at once, with individual progress tra

... [Conteúdo excedente compactado para economia de tokens] ...

---
## Arquivo de Referência: `dwipe/NvmeTool.py`

import os
import json
import subprocess
import io
import re
import time
from types import SimpleNamespace
from .Utils import Utils

class NvmeTool:
    """NVMe equivalent of SataTool using nvme-cli."""
    
    def __init__(self, device_name, timeout=10):
        self.timeout = timeout
        # Handle /dev/nvme0n1 or nvme0n1
        if device_name.startswith('/dev/'):
            self.device_name = device_name[len('/dev/'):]
            self.device_path = device_name
        else:
            self.device_name = device_name
            self.device_path = f'/dev/{self.device_name}'
        
        self.caps = None  # Stores parsed sanitize/format capabilities
        self.job = SimpleNamespace()
        self.job.process = None
        self.job.wipe_started_mono = None
        self.job.est_secs = 60 # NVMe is usually much faster than SATA
        self.last_command = None  # Store the last command executed
        
    def run_nvme_cmd(self, args, json_out=True):
        """Helper to run nvme-cli commands."""
        cmd = ['nvme'] + args
        if json_out:
            cmd += ['-o', 'json']
        
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout)
            if json_out and res.stdout:
                return json.loads(res.stdout)
            return res
        except (OSError, subprocess.SubprocessError, ValueError) as e:
            Utils.get_logger().debug(f"nvme command {cmd!r} failed: {e}")
            return None

    def get_supported_lbaf(self):
        """Get a supported LBA format index.

        Queries the namespace to find supported LBA formats and returns
        one that should work. Returns the currently active format as first choice.

        Returns:
            int: LBAF index (0-15)
        """
        try:
            # Query namespace
            data = self.run_nvme_cmd(['id-ns', self.device_path])
            if data:
                # Get currently active format
                flbas = data.get('flbas', 0)
                if isinstance(flbas, dict):
                    current_lbaf = flbas.get('format', 0)
                else:
                    current_lbaf = int(flbas) & 0x0F

                # Try to get list of supported formats
                lbafs = data.get('lbafs', [])
                if lbafs and isinstance(lbafs, list):
                    # Check if current format is in supported list
                    if current_lbaf < len(lbafs):
                        return current_lbaf
                    # Otherwise return first supported format
                    if len(lbafs) > 0:
                        return 0

                return current_lbaf
        except (KeyError, TypeError, ValueError, AttributeError) as e:
            Utils.get_logger().debug(f"get_supported_lbaf failed: {e}")
        return 0  # Default to format 0

    def refresh_capabilities(self):
        """
        Detects if Sanitize and Format (Crypto/Erase) are supported.
        NVMe Sanitize: Check 'id-ctrl' for 'sanicap'
        NVMe Format: Check 'id-ctrl' for 'fna'
        """
        data = self.run_nvme_cmd(['id-ctrl', self.device_path])
        caps = SimpleNamespace(
            has_sanitize=False,
            crypto_erase_supported=False,
            block_erase_supported=False,
            overwrite_supported=False,
            format_supported=False,
            format_crypto_supported=False,
            raw_data=data
        )

        if data:
            # Sanitize Capabilities (sanicap)
            has_san, crypt, block, ovwr = Utils.parse_nvme_sanitize_flags(data)
            caps.has_sanitize = has_san
            caps.crypto_erase_supported = crypt
            caps.block_erase_supported = block
            caps.overwrite_supported = ovwr

            # Optional NVM Command Support (oncs)
            # Bit 2: Format NVM command is supported
            oncs = data.get('oncs', 0)
            caps.format_supported = bool(oncs & 0x04)

            # Format Capabilities (fna)
            # Bit 2 indicates if Crypto Erase is supported via Format command
            fna = data.get('fna', 0)
            caps.format_crypto_supported = bool(fna & 0x04) and caps.format_supported

        self.caps = caps
        return caps

    def get_wipe_verdict(self, method='sanitize_block'):
        """Determines if the drive can be wiped with the specified method.

        Args:
            method: Wipe method ('sanitize_block', 'sanitize_crypto', 'sanitize_overwrite',
                               'format_erase', 'format_crypto')

        Returns:
            'OK' if supported, or error reason string
        """
        if not self.caps:
            self.refresh_capabilities()

        # Check if the specific method is supported
        if method == 'sanitize_block':
            if not self.caps.block_erase_supported:
                return "Block Erase not supported"
        elif method == 'sanitize_crypto':
            if not self.caps.crypto_erase_supported:
                return "Crypto Erase not supported"
        elif method == 'sanitize_overwrite':
            if not self.caps.overwrite_supported:
                return "Overwrite not supported"
        elif method in ('format_erase', 'format_crypto'):
            if not self.caps.format_supported:
                return "Format not supported"
        else:
            return f"Unknown method: {method}"

        # NVMe drives don't 'freeze' like SATA, but they can be Read-Only
        # or have Namespace management locks.
        return "OK"

    def start_wipe(self, method='format_crypto'):
        ctrl_path = re.sub(r'n\d+$', '', self.device_path)

        # 1. Determine the Best Command
        # If the drive supports Sanitize, it's MUCH more 'general' than Format
        if method.startswith('sanitize'):
            mode_map = {'sanitize_block': '2',
                        'sanitize_crypto': '4',
                        'sanitize_overwrite': '3'}
            cmd 

... [Conteúdo excedente compactado para economia de tokens] ...
