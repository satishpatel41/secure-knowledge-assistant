(function () {
  "use strict";

  const STORAGE_KEY = "ska_demo_api_key";
  const VALID_KEYS = new Set(["hr_key", "finance_key", "general_key"]);

  const selectEl = document.getElementById("api-key-select");
  const formEl = document.getElementById("ask-form");
  const inputEl = document.getElementById("question-input");
  const submitBtn = document.getElementById("submit-btn");
  const chatLog = document.getElementById("chat-log");
  const refreshSourcesBtn = document.getElementById("refresh-sources");
  const sourcesList = document.getElementById("sources-list");
  const sourcesStatus = document.getElementById("sources-status");
  const tabButtons = document.querySelectorAll(".tabs button");

  function loadStoredKey() {
    try {
      const stored = sessionStorage.getItem(STORAGE_KEY);
      if (stored && VALID_KEYS.has(stored)) {
        selectEl.value = stored;
      }
    } catch {
      /* sessionStorage unavailable */
    }
  }

  function persistKey(value) {
    if (!VALID_KEYS.has(value)) {
      return;
    }
    try {
      sessionStorage.setItem(STORAGE_KEY, value);
    } catch {
      /* ignore */
    }
  }

  function currentKey() {
    return selectEl.value;
  }

  function apiHeaders() {
    return {
      "Content-Type": "application/json",
      "X-API-Key": currentKey(),
    };
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  function appendMessage(role, html) {
    const article = document.createElement("article");
    article.className = "msg " + role;
    article.innerHTML = html;
    chatLog.appendChild(article);
    article.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function setLoading(loading) {
    submitBtn.disabled = loading;
    inputEl.disabled = loading;
    submitBtn.textContent = loading ? "Sending…" : "Send";
  }

  async function postAsk(question) {
    const res = await fetch("/ask", {
      method: "POST",
      headers: apiHeaders(),
      body: JSON.stringify({ question }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const detail = typeof data.detail === "string" ? data.detail : res.statusText;
      throw new Error(detail || "Request failed");
    }
    return data;
  }

  function renderAssistantMessage(data) {
    const refused = Boolean(data.refused);
    const badgeClass = refused ? "refused" : "answered";
    const badgeLabel = refused ? "Refused / not found" : "Answered";

    let citationsHtml = "";
    const citations = Array.isArray(data.citations) ? data.citations : [];
    if (citations.length > 0) {
      const items = citations.map((c) => "<li>" + escapeHtml(String(c)) + "</li>").join("");
      citationsHtml = '<div class="citations"><h3>Citations</h3><ul>' + items + "</ul></div>";
    } else if (refused) {
      citationsHtml =
        '<p class="hint" style="margin-top:0.75rem">No citations — knowledge was withheld or unavailable for this key.</p>';
    }

    const html =
      '<div class="meta">Assistant <span class="badge ' +
      badgeClass +
      '">' +
      badgeLabel +
      "</span></div>" +
      '<div class="body">' +
      escapeHtml(data.answer || "") +
      "</div>" +
      citationsHtml;

    appendMessage("assistant", html);
  }

  formEl.addEventListener("submit", async function (e) {
    e.preventDefault();
    const question = inputEl.value.trim();
    if (!question) {
      return;
    }

    persistKey(currentKey());

    appendMessage(
      "user",
      '<div class="meta">You</div><div class="body">' + escapeHtml(question) + "</div>"
    );

    appendMessage(
      "assistant",
      '<div class="meta">Assistant</div><div class="body loading-dots">Thinking</div>'
    );
    const loadingNode = chatLog.lastElementChild;

    setLoading(true);
    try {
      const data = await postAsk(question);
      loadingNode.remove();
      renderAssistantMessage(data);
      inputEl.value = "";
    } catch (err) {
      loadingNode.remove();
      appendMessage(
        "error",
        '<div class="meta">Error</div><div class="body">' + escapeHtml(err.message) + "</div>"
      );
    } finally {
      setLoading(false);
      inputEl.focus();
    }
  });

  async function fetchSources() {
    sourcesStatus.textContent = "Loading…";
    sourcesList.innerHTML = "";
    persistKey(currentKey());

    try {
      const res = await fetch("/mcp/list_sources", { headers: apiHeaders() });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const detail = typeof data.detail === "string" ? data.detail : res.statusText;
        throw new Error(detail || "Could not load sources");
      }

      const sources = data.sources || [];
      if (sources.length === 0) {
        sourcesStatus.textContent = "No visible documents for this key.";
        return;
      }

      sourcesStatus.textContent = sources.length + " document(s) visible to this key.";
      sourcesList.innerHTML = sources
        .map(function (s) {
          return (
            '<article class="source-card">' +
            "<h3>" +
            escapeHtml(s.title || s.doc_id) +
            "</h3>" +
            '<p class="meta-line"><strong>ID:</strong> ' +
            escapeHtml(s.doc_id) +
            " · <strong>Team:</strong> " +
            escapeHtml(s.team) +
            " · v" +
            escapeHtml(String(s.version)) +
            (s.date ? " · " + escapeHtml(s.date) : "") +
            "</p></article>"
          );
        })
        .join("");
    } catch (err) {
      sourcesStatus.textContent = "";
      sourcesList.innerHTML =
        '<p class="msg error"><span class="body">' + escapeHtml(err.message) + "</span></p>";
    }
  }

  refreshSourcesBtn.addEventListener("click", fetchSources);

  selectEl.addEventListener("change", function () {
    persistKey(selectEl.value);
  });

  tabButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      const panelId = btn.getAttribute("data-panel");
      tabButtons.forEach(function (b) {
        b.setAttribute("aria-selected", b === btn ? "true" : "false");
      });
      document.querySelectorAll(".panel").forEach(function (panel) {
        const active = panel.id === panelId;
        panel.classList.toggle("active", active);
        panel.hidden = !active;
      });
      if (panelId === "panel-sources" && sourcesList.children.length === 0) {
        fetchSources();
      }
    });
  });

  loadStoredKey();
})();