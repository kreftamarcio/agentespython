const fs = require("fs");
const path = require("path");
const { exec } = require("child_process");

function expandHome(p) {
  if (!p) return p;
  if (p === "~") return process.env.HOME || p;
  if (p.startsWith("~/")) return path.join(process.env.HOME || "", p.slice(2));
  return p;
}

function parseToolCalls(text) {
  const calls = [];
  const regex = /<tool_call>\s*([\s\S]*?)\s*<\/tool_call>/g;
  let match;
  while ((match = regex.exec(text)) !== null) {
    try {
      const parsed = JSON.parse(match[1]);
      if (parsed && typeof parsed.tool === "string") {
        calls.push({ tool: parsed.tool, args: parsed.args || {} });
      }
    } catch {
      // Ignore malformed JSON tool_call blocks
    }
  }
  return calls;
}

function runCommand(command, cwd, timeoutMs = 45000) {
  return new Promise((resolve) => {
    const workDir = expandHome(cwd) || process.env.HOME || "/";
    exec(
      command,
      {
        cwd: fs.existsSync(workDir) ? workDir : "/",
        shell: "/bin/bash",
        timeout: timeoutMs,
        maxBuffer: 1024 * 1024 * 4,
        env: { ...process.env, DEBIAN_FRONTEND: "noninteractive" },
      },
      (err, stdout, stderr) => {
        const exitCode = err ? (typeof err.code === "number" ? err.code : 1) : 0;
        const out = [stdout, stderr].filter(Boolean).join("\n--- STDERR ---\n").trim();
        const clipped = out.length > 12000 ? out.slice(0, 12000) + "\n... [truncado]" : out;
        resolve({
          ok: exitCode === 0,
          exitCode,
          output: clipped || (exitCode === 0 ? "(sem saida)" : String(err?.message || "Erro")),
        });
      }
    );
  });
}

async function executeTool(call, defaultCwd) {
  const { tool, args } = call;
  try {
    if (tool === "run_command") {
      const cmd = String(args.command || "").trim();
      if (!cmd) return { ok: false, output: "Erro: 'command' vazio." };
      const res = await runCommand(cmd, args.cwd || defaultCwd, args.timeout_ms || 45000);
      return { ok: res.ok, output: `exit=${res.exitCode}\n${res.output}` };
    }

    if (tool === "read_file") {
      const target = expandHome(String(args.path || ""));
      if (!target || !fs.existsSync(target)) {
        return { ok: false, output: `Arquivo nao encontrado: ${target}` };
      }
      const lines = fs.readFileSync(target, "utf8").split(/\r?\n/);
      const start = Math.max(1, Number(args.start_line || 1));
      const end = Math.min(lines.length, Number(args.end_line || start + 199));
      const slice = lines.slice(start - 1, end).map((l, i) => `${start + i}: ${l}`);
      return {
        ok: true,
        output: `Arquivo: ${target} (linhas ${start}-${end} de ${lines.length})\n${slice.join("\n")}`,
      };
    }

    if (tool === "write_file") {
      const target = expandHome(String(args.path || ""));
      if (!target) return { ok: false, output: "Erro: 'path' vazio." };
      fs.mkdirSync(path.dirname(target), { recursive: true });
      fs.writeFileSync(target, String(args.content ?? ""), "utf8");
      return { ok: true, output: `Arquivo gravado com sucesso: ${target}` };
    }

    if (tool === "edit_file") {
      const target = expandHome(String(args.path || ""));
      if (!target || !fs.existsSync(target)) {
        return { ok: false, output: `Arquivo nao encontrado: ${target}` };
      }
      const raw = fs.readFileSync(target, "utf8");
      const oldText = String(args.target || "");
      const newText = String(args.replacement ?? "");
      if (!oldText || !raw.includes(oldText)) {
        return { ok: false, output: `Trecho 'target' nao encontrado em ${target}` };
      }
      const updated = raw.split(oldText).join(newText);
      fs.writeFileSync(target, updated, "utf8");
      return { ok: true, output: `Edicao aplicada com sucesso em: ${target}` };
    }

    if (tool === "list_dir") {
      const target = expandHome(String(args.path || defaultCwd || "."));
      if (!fs.existsSync(target)) return { ok: false, output: `Diretorio inexistente: ${target}` };
      const entries = fs.readdirSync(target, { withFileTypes: true }).slice(0, 150);
      const list = entries.map((e) => `${e.isDirectory() ? "[DIR]" : "[FILE]"} ${e.name}`);
      return { ok: true, output: `Conteudo de ${target}:\n${list.join("\n")}` };
    }

    if (tool === "search_text") {
      const query = String(args.query || "").replace(/'/g, "'\\''");
      const dir = expandHome(String(args.path || defaultCwd || "."));
      const res = await runCommand(
        `rg -n --max-count 40 '${query}' '${dir}' 2>/dev/null || grep -rn '${query}' '${dir}' | head -n 40`,
        defaultCwd,
        15000
      );
      return { ok: true, output: res.output };
    }

    return { ok: false, output: `Ferramenta desconhecida: ${tool}` };
  } catch (err) {
    return { ok: false, output: `Excecao em ${tool}: ${err.message}` };
  }
}

module.exports = { parseToolCalls, executeTool, runCommand };

