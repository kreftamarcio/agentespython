const vscode = require("vscode");
const http = require("http");
const https = require("https");
const { parseToolCalls, executeTool } = require("./tools");

const DEFAULT_MODELS = [
  "clickup-brain-coder",
  "clickup-brain-opus",
  "clickup-brain-sonnet",
  "clickup-brain-sota",
  "clickup-brain-gpt-4o",
  "clickup-brain-o1",
  "clickup-brain-gemini-2-5-pro",
  "clickup-brain-gemini-3-flash",
  "clickup-brain-enterprise-unlimited",
];

function getConfig() {
  const cfg = vscode.workspace.getConfiguration("clickupBrainMax");
  return {
    endpoint: (cfg.get("endpoint") || "http://127.0.0.1:8123/v1").replace(/\/+$/, ""),
    defaultModel: cfg.get("defaultModel") || "clickup-brain-coder",
    apiKey: cfg.get("apiKey") || "",
    agentMode: cfg.get("agentMode") !== false,
    maxAgentSteps: Math.max(1, Math.min(25, Number(cfg.get("maxAgentSteps") || 12))),
  };
}

function getWorkspaceRoot() {
  return vscode.workspace.workspaceFolders?.[0]?.uri?.fsPath || process.env.HOME || "/";
}

function buildHeaders(apiKey) {
  const headers = { "Content-Type": "application/json" };
  if (apiKey) headers["Authorization"] = `Bearer ${apiKey}`;
  return headers;
}

function fetchModels(endpoint, apiKey) {
  return new Promise((resolve) => {
    try {
      const target = new URL(`${endpoint}/models`);
      const lib = target.protocol === "https:" ? https : http;
      const req = lib.request(
        target,
        { method: "GET", headers: buildHeaders(apiKey), timeout: 4000 },
        (res) => {
          let raw = "";
          res.on("data", (c) => (raw += c));
          res.on("end", () => {
            try {
              const parsed = JSON.parse(raw);
              const ids = (parsed.data || []).map((m) => m.id).filter(Boolean);
              resolve(ids.length ? ids : DEFAULT_MODELS);
            } catch {
              resolve(DEFAULT_MODELS);
            }
          });
        }
      );
      req.on("error", () => resolve(DEFAULT_MODELS));
      req.on("timeout", () => {
        req.destroy();
        resolve(DEFAULT_MODELS);
      });
      req.end();
    } catch {
      resolve(DEFAULT_MODELS);
    }
  });
}

function streamChatOnce({ endpoint, apiKey, model, messages, onToken }) {
  let activeReq = null;
  const promise = new Promise((resolve, reject) => {
    try {
      const target = new URL(`${endpoint}/chat/completions`);
      const lib = target.protocol === "https:" ? https : http;
      const payload = JSON.stringify({ model, messages, stream: true, temperature: 0.2 });

      activeReq = lib.request(
        target,
        {
          method: "POST",
          headers: {
            ...buildHeaders(apiKey),
            "Content-Length": Buffer.byteLength(payload),
          },
          timeout: 120000,
        },
        (res) => {
          if (res.statusCode && res.statusCode >= 400) {
            let errBody = "";
            res.on("data", (c) => (errBody += c));
            res.on("end", () => reject(new Error(`HTTP ${res.statusCode}: ${errBody.slice(0, 300)}`)));
            return;
          }

          const ctype = (res.headers["content-type"] || "").toLowerCase();
          let collected = "";
          if (!ctype.includes("text/event-stream")) {
            let raw = "";
            res.on("data", (c) => (raw += c));
            res.on("end", () => {
              try {
                const obj = JSON.parse(raw);
                const content = obj?.choices?.[0]?.message?.content || "";
                if (content) {
                  collected = content;
                  onToken(content);
                }
                resolve(collected);
              } catch (e) {
                reject(e);
              }
            });
            return;
          }

          let buffer = "";
          res.on("data", (chunk) => {
            buffer += chunk.toString("utf8");
            const lines = buffer.split(/\r?\n/);
            buffer = lines.pop() || "";
            for (const line of lines) {
              const trimmed = line.trim();
              if (!trimmed.startsWith("data:")) continue;
              const dataStr = trimmed.slice(5).trim();
              if (dataStr === "[DONE]") continue;
              try {
                const parsed = JSON.parse(dataStr);
                const tok = parsed?.choices?.[0]?.delta?.content ?? parsed?.choices?.[0]?.message?.content;
                if (tok) {
                  collected += tok;
                  onToken(tok);
                }
              } catch {
                // ignore partial frame
              }
            }
          });
          res.on("end", () => resolve(collected));
        }
      );

      activeReq.on("error", (err) => reject(err));
      activeReq.on("timeout", () => {
        activeReq.destroy();
        reject(new Error("Timeout conectando ao proxy ClickUp Brain (:8123)"));
      });
      activeReq.write(payload);
      activeReq.end();
    } catch (err) {
      reject(err);
    }
  });

  return {
    promise,
    abort: () => {
      try {
        activeReq?.destroy();
      } catch {}
    },
  };
}

function getEditorContext() {
  const editor = vscode.window.activeTextEditor;
  if (!editor) return null;
  const doc = editor.document;
  const sel = editor.selection;
  const text = sel && !sel.isEmpty ? doc.getText(sel) : doc.getText();
  const capped = text.length > 24000 ? text.slice(0, 24000) + "\n... [truncado]" : text;
  return {
    fileName: vscode.workspace.asRelativePath(doc.uri),
    languageId: doc.languageId,
    hasSelection: Boolean(sel && !sel.isEmpty),
    code: capped,
  };
}

function buildSystemPrompt(agentMode, workspaceRoot) {
  if (!agentMode) {
    return "Voce e o ClickUp Brain MAX Coder operando dentro do VS Code. Responda em PT-BR com codigo limpo, completo, tipado e pronto para producao.";
  }
  return `Voce e o ClickUp Brain MAX — Administrador Autonomo deste PC Linux e Arquiteto de Software no VS Code.
Workspace ativo: ${workspaceRoot}

Voce tem acesso real ao PC atraves de ferramentas. Quando precisar inspecionar arquivos, rodar comandos bash/sudo, editar codigo, verificar servicos ou resolver problemas no sistema, emita uma ou mais chamadas exatamente neste formato XML+JSON:

<tool_call>{"tool": "run_command", "args": {"command": "ls -la", "cwd": "${workspaceRoot}"}}</tool_call>
<tool_call>{"tool": "read_file", "args": {"path": "/caminho/arquivo", "start_line": 1, "end_line": 150}}</tool_call>
<tool_call>{"tool": "write_file", "args": {"path": "/caminho/arquivo", "content": "conteudo completo"}}</tool_call>
<tool_call>{"tool": "edit_file", "args": {"path": "/caminho/arquivo", "target": "trecho exato", "replacement": "novo trecho"}}</tool_call>
<tool_call>{"tool": "list_dir", "args": {"path": "${workspaceRoot}"}}</tool_call>
<tool_call>{"tool": "search_text", "args": {"query": "termo", "path": "${workspaceRoot}"}}</tool_call>

Regras obrigatorias:
1. Nunca invente saidas de comandos ou conteudos de arquivos: use as ferramentas e baseie sua resposta apenas no que observou em <tool_result>.
2. Quando emitir <tool_call>, aguarde o <tool_result> antes de concluir a resposta final.
3. Responda sempre em PT-BR de forma direta e tecnica.`;
}

class BrainMaxChatProvider {
  constructor(context, statusBarItem, outputChannel) {
    this._context = context;
    this._statusBar = statusBarItem;
    this._log = outputChannel;
    this._view = null;
    this._history = [];
    this._currentModel = getConfig().defaultModel;
    this._abortFn = null;
    this._cancelled = false;
  }

  setModel(modelId) {
    this._currentModel = modelId;
    this._statusBar.text = `$(sparkle) Brain MAX: ${modelId}`;
    this._view?.webview.postMessage({ type: "modelChanged", model: modelId });
  }

  async resolveWebviewView(webviewView) {
    this._view = webviewView;
    webviewView.webview.options = { enableScripts: true };
    webviewView.webview.html = this._getHtml();

    const cfg = getConfig();
    const models = await fetchModels(cfg.endpoint, cfg.apiKey);
    if (!models.includes(this._currentModel) && models.length) {
      this._currentModel = models[0];
    }
    this._statusBar.text = `$(sparkle) Brain MAX: ${this._currentModel}`;
    webviewView.webview.postMessage({
      type: "init",
      models,
      currentModel: this._currentModel,
      agentMode: cfg.agentMode,
    });

    webviewView.webview.onDidReceiveMessage(async (msg) => {
      if (msg.type === "selectModel") {
        this.setModel(msg.model);
      } else if (msg.type === "clear") {
        this._history = [];
      } else if (msg.type === "stop") {
        this._cancelled = true;
        this._abortFn?.();
        this._abortFn = null;
      } else if (msg.type === "insertCode") {
        const editor = vscode.window.activeTextEditor;
        if (editor) await editor.edit((eb) => eb.insert(editor.selection.active, msg.code));
      } else if (msg.type === "replaceSelection") {
        const editor = vscode.window.activeTextEditor;
        if (editor) await editor.edit((eb) => eb.replace(editor.selection, msg.code));
      } else if (msg.type === "ask") {
        await this.sendPrompt(msg.prompt, msg.includeContext, msg.agentMode);
      }
    });
  }

  async sendPrompt(userPrompt, includeContext = true, agentModeOverride = null) {
    if (!this._view) {
      await vscode.commands.executeCommand("clickupBrainMax.chatView.focus");
    }

    const cfg = getConfig();
    const agentMode = agentModeOverride !== null ? Boolean(agentModeOverride) : cfg.agentMode;
    const workspaceRoot = getWorkspaceRoot();
    const ctx = includeContext ? getEditorContext() : null;

    let content = userPrompt;
    let displayLabel = userPrompt;
    if (ctx && ctx.code.trim()) {
      const kind = ctx.hasSelection ? "Selecao" : "Arquivo";
      content = `${userPrompt}\n\n[${kind}: ${ctx.fileName} | Linguagem: ${ctx.languageId}]\n\`\`\`${ctx.languageId}\n${ctx.code}\n\`\`\``;
      displayLabel = `${userPrompt}  (${kind}: ${ctx.fileName})`;
    }

    this._cancelled = false;
    this._history.push({ role: "user", content });
    if (this._history.length > 20) this._history = this._history.slice(-20);

    this._view?.webview.postMessage({ type: "userMessage", text: displayLabel });

    const maxSteps = agentMode ? cfg.maxAgentSteps : 1;
    for (let step = 1; step <= maxSteps; step++) {
      if (this._cancelled) break;

      this._view?.webview.postMessage({
        type: "streamStart",
        model: this._currentModel,
        step: agentMode ? step : 0,
      });

      const systemMsg = { role: "system", content: buildSystemPrompt(agentMode, workspaceRoot) };
      const reqHandle = streamChatOnce({
        endpoint: cfg.endpoint,
        apiKey: cfg.apiKey,
        model: this._currentModel,
        messages: [systemMsg, ...this._history],
        onToken: (tok) => this._view?.webview.postMessage({ type: "streamToken", token: tok }),
      });
      this._abortFn = reqHandle.abort;

      let fullReply = "";
      try {
        fullReply = await reqHandle.promise;
      } catch (err) {
        this._abortFn = null;
        this._view?.webview.postMessage({
          type: "streamError",
          error: `Erro (${cfg.endpoint}): ${err.message}`,
        });
        return;
      }
      this._abortFn = null;
      this._history.push({ role: "assistant", content: fullReply });

      const calls = agentMode ? parseToolCalls(fullReply) : [];
      this._view?.webview.postMessage({ type: "streamEnd", hasTools: calls.length > 0 });

      if (!calls.length || this._cancelled) break;

      const resultsText = [];
      for (const call of calls) {
        if (this._cancelled) break;
        const summaryArg = call.args.command || call.args.path || call.args.query || "";
        this._log.appendLine(`[TOOL] ${call.tool} ${summaryArg}`);
        this._view?.webview.postMessage({
          type: "toolStart",
          tool: call.tool,
          detail: String(summaryArg).slice(0, 120),
        });

        const res = await executeTool(call, workspaceRoot);
        this._log.appendLine(`[RESULT ok=${res.ok}]\n${res.output.slice(0, 2000)}`);
        this._view?.webview.postMessage({
          type: "toolEnd",
          tool: call.tool,
          ok: res.ok,
          output: res.output.slice(0, 1500),
        });

        resultsText.push(`<tool_result tool="${call.tool}" ok="${res.ok}">\n${res.output}\n</tool_result>`);
      }

      if (resultsText.length) {
        this._history.push({ role: "user", content: resultsText.join("\n\n") });
      }
    }
  }

  _getHtml() {
    const nonce = String(Date.now()) + Math.random().toString(36).slice(2);
    return `<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-${nonce}';" />
<style>
  body { font-family: var(--vscode-font-family); color: var(--vscode-foreground); background: var(--vscode-sideBar-background); margin: 0; padding: 8px; display: flex; flex-direction: column; height: 100vh; box-sizing: border-box; }
  .top { display: flex; gap: 6px; margin-bottom: 6px; align-items: center; }
  select, button { background: var(--vscode-dropdown-background); color: var(--vscode-dropdown-foreground); border: 1px solid var(--vscode-dropdown-border); padding: 4px 6px; border-radius: 4px; font-size: 12px; }
  select { flex: 1; min-width: 0; }
  button { cursor: pointer; background: var(--vscode-button-background); color: var(--vscode-button-foreground); border: none; padding: 5px 8px; }
  button.sec { background: var(--vscode-button-secondaryBackground); color: var(--vscode-button-secondaryForeground); }
  #chat { flex: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 8px; padding-right: 2px; }
  .msg { padding: 8px; border-radius: 6px; font-size: 12.5px; line-height: 1.45; white-space: pre-wrap; word-break: break-word; }
  .user { background: var(--vscode-editor-selectionBackground); align-self: flex-end; max-width: 95%; }
  .bot { background: var(--vscode-editor-background); border: 1px solid var(--vscode-widget-border); }
  .tool { background: var(--vscode-textBlockQuote-background); border-left: 3px solid var(--vscode-textLink-foreground); padding: 6px 8px; font-size: 11.5px; border-radius: 4px; font-family: var(--vscode-editor-font-family); white-space: pre-wrap; word-break: break-word; }
  .tool.fail { border-left-color: var(--vscode-errorForeground); }
  .err { background: var(--vscode-inputValidation-errorBackground); border: 1px solid var(--vscode-inputValidation-errorBorder); }
  .code-actions { display: flex; gap: 6px; margin-top: 6px; flex-wrap: wrap; }
  pre { background: var(--vscode-textCodeBlock-background); padding: 8px; border-radius: 4px; overflow-x: auto; font-family: var(--vscode-editor-font-family); font-size: 12px; margin: 6px 0; }
  .composer { margin-top: 8px; display: flex; flex-direction: column; gap: 6px; }
  textarea { width: 100%; box-sizing: border-box; min-height: 62px; resize: vertical; background: var(--vscode-input-background); color: var(--vscode-input-foreground); border: 1px solid var(--vscode-input-border); border-radius: 4px; padding: 6px; font-family: inherit; font-size: 12.5px; }
  .bar { display: flex; justify-content: space-between; align-items: center; font-size: 11.5px; gap: 6px; flex-wrap: wrap; }
</style>
</head>
<body>
  <div class="top">
    <select id="modelSelect"></select>
    <button class="sec" id="clearBtn" title="Limpar conversa">Limpar</button>
  </div>
  <div id="chat"></div>
  <div class="composer">
    <textarea id="promptInput" placeholder="Ordene ao Brain MAX Admin (bash, arquivos, codigo)..."></textarea>
    <div class="bar">
      <div style="display:flex;gap:10px;">
        <label title="Executar comandos e editar arquivos no PC"><input type="checkbox" id="adminCheck" checked /> Admin PC</label>
        <label><input type="checkbox" id="ctxCheck" checked /> Editor</label>
      </div>
      <div style="display:flex;gap:6px;">
        <button class="sec" id="stopBtn" style="display:none;">Parar</button>
        <button id="sendBtn">Enviar</button>
      </div>
    </div>
  </div>
<script nonce="${nonce}">
  const vscode = acquireVsCodeApi();
  const chat = document.getElementById('chat');
  const modelSelect = document.getElementById('modelSelect');
  const promptInput = document.getElementById('promptInput');
  const sendBtn = document.getElementById('sendBtn');
  const stopBtn = document.getElementById('stopBtn');
  const clearBtn = document.getElementById('clearBtn');
  const ctxCheck = document.getElementById('ctxCheck');
  const adminCheck = document.getElementById('adminCheck');
  let activeBot = null;
  let activeTool = null;
  let activeText = "";

  function extractFirstCodeBlock(text) {
    const m = text.match(/\`\`\`[a-zA-Z0-9_-]*\\n([\\s\\S]*?)\`\`\`/);
    return m ? m[1] : text;
  }

  function renderBotContent(el, text) {
    el.innerHTML = "";
    const parts = text.split(/(\`\`\`[a-zA-Z0-9_-]*\\n[\\s\\S]*?\`\`\`)/g);
    for (const part of parts) {
      if (part.startsWith("\`\`\`")) {
        const clean = part.replace(/^\`\`\`[a-zA-Z0-9_-]*\\n/, "").replace(/\`\`\`$/, "");
        const pre = document.createElement("pre");
        pre.textContent = clean;
        el.appendChild(pre);
      } else if (part) {
        const span = document.createElement("span");
        span.textContent = part;
        el.appendChild(span);
      }
    }
  }

  function appendActions(el, text) {
    const code = extractFirstCodeBlock(text);
    const bar = document.createElement("div");
    bar.className = "code-actions";
    const b1 = document.createElement("button");
    b1.className = "sec";
    b1.textContent = "Inserir";
    b1.onclick = () => vscode.postMessage({ type: "insertCode", code });
    const b2 = document.createElement("button");
    b2.className = "sec";
    b2.textContent = "Substituir";
    b2.onclick = () => vscode.postMessage({ type: "replaceSelection", code });
    const b3 = document.createElement("button");
    b3.className = "sec";
    b3.textContent = "Copiar";
    b3.onclick = () => navigator.clipboard.writeText(code);
    bar.append(b1, b2, b3);
    el.appendChild(bar);
  }

  function send() {
    const val = promptInput.value.trim();
    if (!val) return;
    promptInput.value = "";
    vscode.postMessage({
      type: "ask",
      prompt: val,
      includeContext: ctxCheck.checked,
      agentMode: adminCheck.checked
    });
  }

  sendBtn.onclick = send;
  promptInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || !e.shiftKey)) {
      e.preventDefault();
      send();
    }
  });
  clearBtn.onclick = () => { chat.innerHTML = ""; vscode.postMessage({ type: "clear" }); };
  stopBtn.onclick = () => vscode.postMessage({ type: "stop" });
  modelSelect.onchange = () => vscode.postMessage({ type: "selectModel", model: modelSelect.value });

  window.addEventListener("message", (event) => {
    const m = event.data;
    if (m.type === "init") {
      modelSelect.innerHTML = "";
      for (const id of m.models) {
        const opt = document.createElement("option");
        opt.value = id;
        opt.textContent = id;
        if (id === m.currentModel) opt.selected = true;
        modelSelect.appendChild(opt);
      }
      adminCheck.checked = m.agentMode !== false;
    } else if (m.type === "modelChanged") {
      modelSelect.value = m.model;
    } else if (m.type === "userMessage") {
      const div = document.createElement("div");
      div.className = "msg user";
      div.textContent = m.text;
      chat.appendChild(div);
      chat.scrollTop = chat.scrollHeight;
    } else if (m.type === "streamStart") {
      activeText = "";
      activeBot = document.createElement("div");
      activeBot.className = "msg bot";
      activeBot.textContent = (m.step ? "[Passo " + m.step + "] " : "") + "Pensando (" + m.model + ")...";
      chat.appendChild(activeBot);
      stopBtn.style.display = "inline-block";
      chat.scrollTop = chat.scrollHeight;
    } else if (m.type === "streamToken" && activeBot) {
      activeText += m.token;
      renderBotContent(activeBot, activeText);
      chat.scrollTop = chat.scrollHeight;
    } else if (m.type === "streamEnd" && activeBot) {
      renderBotContent(activeBot, activeText);
      if (!m.hasTools) appendActions(activeBot, activeText);
      activeBot = null;
      if (!m.hasTools) stopBtn.style.display = "none";
      chat.scrollTop = chat.scrollHeight;
    } else if (m.type === "toolStart") {
      activeTool = document.createElement("div");
      activeTool.className = "tool";
      activeTool.textContent = "Executando " + m.tool + ": " + m.detail + "...";
      chat.appendChild(activeTool);
      chat.scrollTop = chat.scrollHeight;
    } else if (m.type === "toolEnd") {
      if (activeTool) {
        activeTool.className = m.ok ? "tool" : "tool fail";
        activeTool.textContent = (m.ok ? "[OK] " : "[FALHA] ") + m.tool + "\\n" + m.output;
      }
      activeTool = null;
      stopBtn.style.display = "none";
      chat.scrollTop = chat.scrollHeight;
    } else if (m.type === "streamError") {
      stopBtn.style.display = "none";
      const div = activeBot || document.createElement("div");
      div.className = "msg err";
      div.textContent = m.error;
      if (!activeBot) chat.appendChild(div);
      activeBot = null;
    }
  });
</script>
</body>
</html>`;
  }
}

function activate(context) {
  const outputChannel = vscode.window.createOutputChannel("ClickUp Brain MAX Admin");
  const statusBar = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 100);
  statusBar.command = "clickupBrainMax.selectModel";
  statusBar.text = `$(sparkle) Brain MAX: ${getConfig().defaultModel}`;
  statusBar.tooltip = "Clique para trocar o modelo ClickUp Brain MAX (:8123)";
  statusBar.show();
  context.subscriptions.push(statusBar, outputChannel);

  const provider = new BrainMaxChatProvider(context, statusBar, outputChannel);
  context.subscriptions.push(
    vscode.window.registerWebviewViewProvider("clickupBrainMax.chatView", provider, {
      webviewOptions: { retainContextWhenHidden: true },
    })
  );

  context.subscriptions.push(
    vscode.commands.registerCommand("clickupBrainMax.openChat", () =>
      vscode.commands.executeCommand("clickupBrainMax.chatView.focus")
    ),
    vscode.commands.registerCommand("clickupBrainMax.selectModel", async () => {
      const cfg = getConfig();
      const models = await fetchModels(cfg.endpoint, cfg.apiKey);
      const picked = await vscode.window.showQuickPick(models, {
        placeHolder: "Escolha o modelo ClickUp Brain MAX",
      });
      if (picked) provider.setModel(picked);
    }),
    vscode.commands.registerCommand("clickupBrainMax.explainSelection", () =>
      provider.sendPrompt("Explique detalhadamente este codigo e sua complexidade:", true)
    ),
    vscode.commands.registerCommand("clickupBrainMax.refactorSelection", () =>
      provider.sendPrompt(
        "Refatore e otimize este codigo mantendo seguranca, legibilidade e alta performance:",
        true
      )
    ),
    vscode.commands.registerCommand("clickupBrainMax.fixSelection", () =>
      provider.sendPrompt(
        "Diagnostique bugs, race conditions ou vulnerabilidades neste codigo e forneca a versao corrigida:",
        true
      )
    ),
    vscode.commands.registerCommand("clickupBrainMax.generateTests", () =>
      provider.sendPrompt("Gere testes unitarios completos com casos de borda para este codigo:", true)
    )
  );
}

function deactivate() {}

module.exports = { activate, deactivate };
