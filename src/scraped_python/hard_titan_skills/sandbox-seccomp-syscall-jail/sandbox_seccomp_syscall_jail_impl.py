"""Seccomp whitelist configuration generator for isolated worker jails."""
from typing import List, Dict, Any

class SeccompFilterConfig:
    ALLOWED_SYSCALLS: List[str] = [
        "read", "write", "close", "fstat", "mmap",
        "mprotect", "munmap", "brk", "rt_sigaction", "exit_group"
    ]

    def build_bpf_policy(self) -> Dict[str, Any]:
        return {
            "default_action": "SCMP_ACT_KILL_PROCESS",
            "allowed_syscalls_count": len(self.ALLOWED_SYSCALLS),
            "syscalls": self.ALLOWED_SYSCALLS,
            "architecture": "ARCH_X86_64",
        }

def test_seccomp_jail() -> Dict[str, Any]:
    cfg = SeccompFilterConfig()
    return cfg.build_bpf_policy()
