"""Git worktree manager simulating atomic subagent workspace forks."""
from typing import Dict, Any, List

class WorktreeIsolationManager:
    def __init__(self, base_repo: str) -> None:
        self.base_repo = base_repo
        self.active_worktrees: List[Dict[str, str]] = []

    def spawn_worktree(self, subagent_id: str, branch_name: str) -> str:
        path = f"{self.base_repo}/.worktrees/{subagent_id}_{branch_name}"
        self.active_worktrees.append({"id": subagent_id, "branch": branch_name, "path": path})
        return path

    def release_worktree(self, subagent_id: str) -> bool:
        initial_len = len(self.active_worktrees)
        self.active_worktrees = [w for w in self.active_worktrees if w["id"] != subagent_id]
        return len(self.active_worktrees) < initial_len

def allocate_subagent_workspace(agent_name: str) -> Dict[str, Any]:
    mgr = WorktreeIsolationManager("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
    worktree_path = mgr.spawn_worktree(agent_name, "feature-ast-optimization")
    return {"workspace": worktree_path, "isolated": True, "active_count": len(mgr.active_worktrees)}
