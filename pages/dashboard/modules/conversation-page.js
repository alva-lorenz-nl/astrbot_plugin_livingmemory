/**
 * Conversation Page - 对话线视图
 * 按 conversation_id 聚合记忆，点击即可跳到记忆列表并按该对话线筛选。
 */

import { esc } from "./utils.js";

export class ConversationPage {
  constructor(state, apiClient, openMemoryFilter) {
    this.state = state;
    this.api = apiClient;
    this.openMemoryFilter = openMemoryFilter;
    this.items = [];
    this.loading = false;
    this.error = "";
    this._bound = false;
  }

  bind() {
    if (this._bound) return;
    const refresh = document.getElementById("conv-refresh");
    if (refresh) refresh.addEventListener("click", () => this.fetch());
    const search = document.getElementById("conv-search");
    if (search) search.addEventListener("input", () => this.render());
    const list = document.getElementById("conv-list");
    if (list) {
      list.addEventListener("click", event => {
        const target = event.target.closest("[data-conversation]");
        if (!target) return;
        const cid = target.getAttribute("data-conversation") || "";
        this.openMemoryFilter?.(cid);
      });
    }
    this._bound = true;
  }

  async fetch() {
    this.bind();
    this.loading = true;
    this.error = "";
    this.render();
    try {
      const data = await this.api.get("conversations", { limit: "200" });
      this.items = Array.isArray(data.items) ? data.items : [];
    } catch (error) {
      this.error = error.message || window.t("conv.loadFail");
      this.items = [];
    } finally {
      this.loading = false;
      this.render();
    }
  }

  formatTime(seconds) {
    const value = Number(seconds) || 0;
    if (value <= 0) return "--";
    const ms = value > 1e12 ? value : value * 1000;
    return new Date(ms).toLocaleString();
  }

  render() {
    const list = document.getElementById("conv-list");
    const empty = document.getElementById("conv-empty");
    const feedback = document.getElementById("conv-feedback");
    if (!list) return;
    if (feedback) {
      feedback.hidden = !this.loading && !this.error;
      feedback.textContent = this.loading
        ? window.t("common.loading")
        : (this.error || "");
      feedback.classList.toggle("is-error", Boolean(this.error) && !this.loading);
    }

    const keyword = (document.getElementById("conv-search")?.value || "").trim().toLowerCase();
    const rows = this.items.filter(item =>
      !keyword || String(item.conversation_id || "").toLowerCase().includes(keyword)
    );

    if (empty) empty.hidden = this.loading || rows.length > 0;
    if (!rows.length) {
      list.innerHTML = "";
      return;
    }

    list.innerHTML = rows.map(item => {
      const cid = String(item.conversation_id || "");
      const count = Number(item.total) || 0;
      const session = item.session_id ? String(item.session_id) : "";
      return (
        '<button class="conv-row" type="button" data-conversation="' + esc(cid) + '">' +
        '<span class="conv-main">' +
        '<span class="conv-id">' + esc(cid) + '</span>' +
        '<span class="conv-sub">' + esc(session ? window.t("conv.session", session) : window.t("conv.noSession")) + '</span>' +
        '</span>' +
        '<span class="conv-meta">' +
        '<span class="type-tag">' + esc(window.t("conv.count", count)) + '</span>' +
        '<span class="conv-time">' + esc(this.formatTime(item.last_active)) + '</span>' +
        '</span>' +
        '</button>'
      );
    }).join("");
  }
}
