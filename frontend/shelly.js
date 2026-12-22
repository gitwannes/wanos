// --- file: frontend/shelly.js ---

/** Labels for the include table. Order matches the bridge SIGNAL_ORDER. */
const SHELLY_SIGNAL_LABELS = {
    relay: "Relay",
    power: "Power (W)",
    energy: "Energy (kWh)",
    voltage: "Voltage (V)",
    frequency: "Frequency (Hz)",
    current: "Current (A)",
    temperature: "Temperature (C)",
};

/**
 * Shelly include page. Scan does not save. Save writes config_shelly.auto.yaml,
 * asks for a full config reload, then shows the same status lines as Hidden devices.
 * G29: uncheck is staged; Save drops idx, name, and History.
 * @returns {object}
 */
function shellyApp() {
    return {
        connected: false,
        isAdmin: true,
        reloadSuppressOverlay: false,
        _hadSnapshot: false,
        errorMessage: "",
        infoMessage: "",
        /** @type {string[]} */
        scanNotes: [],
        /** @type {object[]} */
        devices: [],
        /** True after a scan in this page load. Hides the "not in last scan" note before that. */
        scanned: false,
        busy: false,
        configReloading: false,
        savedFingerprint: "",
        pendingNav: null,
        _allowNavigation: false,

        /** @returns {string} */
        get offlineStatusLine() {
            if (this._hadSnapshot) return "Waiting for live stream...";
            return "Waiting for snapshot...";
        },

        /** @returns {boolean} */
        get dirty() {
            if (!this._hadSnapshot) return false;
            return this._fingerprint() !== this.savedFingerprint;
        },

        init() {
            window.addEventListener("beforeunload", (ev) => {
                if (this.dirty && !this._allowNavigation) {
                    ev.preventDefault();
                    ev.returnValue = "";
                }
            });
            this.loadSaved();
        },

        /** @returns {string} */
        _token() {
            return localStorage.getItem("wanos_jwt") || "";
        },

        /**
         * @param {Response} res
         * @returns {Promise<never>}
         */
        async _reject(res) {
            if (res.status === 401 || res.status === 403) {
                window.location.href = "/login.html";
            }
            const body = await res.json().catch(() => ({}));
            throw new Error(body.error || ("HTTP " + res.status));
        },

        async loadSaved() {
            this.errorMessage = "";
            try {
                const res = await fetch("/api/shelly/config", {
                    headers: { Authorization: "Bearer " + this._token() },
                });
                if (!res.ok) {
                    await this._reject(res);
                    return;
                }
                const data = await res.json();
                this.devices = this._decorateSaved(data.devices || []);
                this.savedFingerprint = this._fingerprint();
                this.connected = true;
                this._hadSnapshot = true;
            } catch (err) {
                this.errorMessage = err.message || "Could not load Shelly config.";
            }
        },

        /**
         * @param {object[]} list
         * @returns {object[]}
         */
        _decorateSaved(list) {
            return (list || []).map((dev) => this._decorateDevice(dev, true));
        },

        /**
         * @param {object} dev
         * @param {boolean} fromDisk
         * @returns {object}
         */
        _decorateDevice(dev, fromDisk) {
            const channels = (dev.channels || []).map((ch) => ({
                switch_id: ch.switch_id,
                signals: (ch.signals || []).map((sig) => ({
                    signal: sig.signal,
                    label: SHELLY_SIGNAL_LABELS[sig.signal] || sig.signal,
                    included: !!sig.included,
                    name: sig.name || "",
                    idx: sig.idx == null ? null : sig.idx,
                    offered: true,
                })),
            }));
            return {
                device_id: dev.device_id,
                host: dev.host || "",
                mac: dev.mac || "",
                model: dev.model || "",
                app: dev.app || "",
                gen: dev.gen || 0,
                fw: dev.fw || "",
                name: dev.name || null,
                auth_en: !!dev.auth_en,
                seen: fromDisk ? false : true,
                channels: channels,
            };
        },

        /**
         * @param {object} dev
         * @returns {string}
         */
        deviceTitle(dev) {
            const named = dev.name && String(dev.name).trim();
            return named || dev.model || dev.device_id;
        },

        /**
         * Merge a scan onto the rows already on screen. Saved idx and names stick.
         * @param {object[]} found
         */
        _mergeScan(found) {
            /** @type {Map<string, object>} */
            const byId = new Map(this.devices.map((dev) => [dev.device_id, dev]));
            const seenIds = new Set();
            for (const row of found || []) {
                seenIds.add(row.device_id);
                const prev = byId.get(row.device_id);
                const prevChannels = new Map((prev && prev.channels ? prev.channels : []).map((ch) => [ch.switch_id, ch]));
                const switchIds = new Set(prevChannels.keys());
                for (const ch of row.channels || []) switchIds.add(ch.switch_id);
                const channels = [];
                const ordered = Array.from(switchIds).sort((a, b) => a - b);
                for (const switchId of ordered) {
                    const oldCh = prevChannels.get(switchId);
                    const newCh = (row.channels || []).find((ch) => ch.switch_id === switchId);
                    const oldSig = new Map((oldCh && oldCh.signals ? oldCh.signals : []).map((sig) => [sig.signal, sig]));
                    const offered = new Set((newCh && newCh.signals ? newCh.signals : []).map((sig) => sig.signal));
                    const names = new Set([...oldSig.keys(), ...offered]);
                    const signals = [];
                    for (const signal of Object.keys(SHELLY_SIGNAL_LABELS)) {
                        if (!names.has(signal)) continue;
                        const old = oldSig.get(signal);
                        signals.push({
                            signal: signal,
                            label: SHELLY_SIGNAL_LABELS[signal] || signal,
                            included: old ? !!old.included : false,
                            name: old && old.name ? old.name : "",
                            idx: old ? old.idx : null,
                            offered: offered.has(signal) || !!(old && (old.included || old.idx != null)),
                        });
                    }
                    channels.push({ switch_id: switchId, signals: signals });
                }
                byId.set(row.device_id, {
                    device_id: row.device_id,
                    host: row.host || (prev && prev.host) || "",
                    mac: row.mac || (prev && prev.mac) || "",
                    model: row.model || (prev && prev.model) || "",
                    app: row.app || (prev && prev.app) || "",
                    gen: row.gen || (prev && prev.gen) || 0,
                    fw: row.fw || (prev && prev.fw) || "",
                    name: row.name || (prev && prev.name) || null,
                    auth_en: !!row.auth_en,
                    seen: true,
                    channels: channels,
                });
            }
            for (const dev of byId.values()) {
                if (!seenIds.has(dev.device_id)) dev.seen = false;
            }
            this.devices = Array.from(byId.values()).sort((a, b) => String(a.device_id).localeCompare(String(b.device_id)));
        },

        /**
         * @param {"mdns"|"sweep"} mode
         */
        async scan(mode) {
            this.busy = true;
            this.errorMessage = "";
            this.infoMessage = "";
            this.scanNotes = [];
            try {
                const res = await fetch("/api/shelly/scan", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: "Bearer " + this._token(),
                    },
                    body: JSON.stringify({ mode: mode }),
                });
                if (!res.ok) {
                    await this._reject(res);
                    return;
                }
                const data = await res.json();
                this._mergeScan(data.devices || []);
                this.scanned = true;
                this.scanNotes = data.errors || [];
                const n = (data.devices || []).length;
                this.infoMessage = "Scan found " + n + " Gen2+ plug" + (n === 1 ? "" : "s") + ".";
            } catch (err) {
                this.errorMessage = err.message || "Scan failed.";
            } finally {
                this.busy = false;
            }
        },

        /**
         * @param {object} dev
         * @param {object} sig
         */
        /**
         * @param {object} dev
         * @param {object} sig
         */
        async onToggle(dev, sig) {
            if (sig.included) {
                if (!String(sig.name || "").trim()) {
                    sig.name = this.deviceTitle(dev) + " " + (sig.label || sig.signal);
                }
                return;
            }
            const guard = window.WanOSIncludeUncheck;
            const ok = guard
                ? await guard.guardUncheck(sig.idx, sig.name, this._token())
                : true;
            if (!ok) {
                sig.included = true;
            }
        },

        /**
         * Copy idxs assigned on save back onto the open rows.
         * @param {object[]} saved
         */
        _copyIdx(saved) {
            const byId = new Map((saved || []).map((dev) => [dev.device_id, dev]));
            for (const dev of this.devices) {
                const fresh = byId.get(dev.device_id);
                if (!fresh) continue;
                for (const ch of dev.channels || []) {
                    const freshCh = (fresh.channels || []).find((row) => row.switch_id === ch.switch_id);
                    if (!freshCh) continue;
                    for (const sig of ch.signals || []) {
                        const freshSig = (freshCh.signals || []).find((row) => row.signal === sig.signal);
                        if (freshSig) {
                            sig.idx = freshSig.idx == null ? null : freshSig.idx;
                            if (!sig.included) sig.name = "";
                        }
                    }
                }
            }
        },

        /** @returns {string} */
        _fingerprint() {
            const lines = [];
            for (const dev of this.devices) {
                for (const ch of dev.channels || []) {
                    for (const sig of ch.signals || []) {
                        lines.push([
                            dev.device_id,
                            dev.host || "",
                            ch.switch_id,
                            sig.signal,
                            sig.included ? "1" : "0",
                            String(sig.name || "").trim(),
                        ].join("\t"));
                    }
                }
            }
            lines.sort();
            return lines.join("\n");
        },

        /** @returns {object[]} */
        _payload() {
            return this.devices.map((dev) => ({
                device_id: dev.device_id,
                host: dev.host || "",
                mac: dev.mac || "",
                model: dev.model || "",
                app: dev.app || "",
                gen: dev.gen || 0,
                fw: dev.fw || "",
                name: dev.name || null,
                auth_en: !!dev.auth_en,
                channels: (dev.channels || []).map((ch) => ({
                    switch_id: ch.switch_id,
                    signals: (ch.signals || []).map((sig) => ({
                        signal: sig.signal,
                        name: String(sig.name || "").trim(),
                        included: !!sig.included,
                    })),
                })),
            }));
        },

        /** @returns {string} */
        _validate() {
            for (const dev of this.devices) {
                for (const ch of dev.channels || []) {
                    for (const sig of ch.signals || []) {
                        if (sig.included && !String(sig.name || "").trim()) {
                            return dev.device_id + " switch " + ch.switch_id + " " + sig.signal + ": name is required";
                        }
                    }
                }
            }
            return "";
        },

        /**
         * @returns {{Authorization: string}}
         */
        _authHeaders() {
            return { Authorization: "Bearer " + this._token() };
        },

        /**
         * @param {object[]} msgs
         * @returns {"ok"|"fail"|null}
         */
        _alertSaysReloadDone(msgs) {
            if (!Array.isArray(msgs)) return null;
            for (const msg of msgs) {
                const text = msg && msg.message ? String(msg.message) : "";
                if (window.WanOSReloadAlerts) {
                    if (window.WanOSReloadAlerts.isFailed(text)) return "fail";
                    if (window.WanOSReloadAlerts.COMPLETE.includes(text)) return "ok";
                } else if (text.includes("Config reload failed")) {
                    return "fail";
                } else if (text.includes("Config reloaded") || text.includes("reloaded.")) {
                    return "ok";
                }
            }
            return null;
        },

        /**
         * Fingerprint reload alerts. A repeat of the same text bumps count and timestamp.
         * @param {object[]} msgs
         * @returns {string}
         */
        _reloadAlertFingerprint(msgs) {
            if (!Array.isArray(msgs)) return "";
            const parts = [];
            for (const msg of msgs) {
                const text = msg && msg.message ? String(msg.message) : "";
                const isReload = window.WanOSReloadAlerts
                    ? (window.WanOSReloadAlerts.COMPLETE.includes(text)
                        || window.WanOSReloadAlerts.isFailed(text)
                        || window.WanOSReloadAlerts.IN_PROGRESS.includes(text))
                    : (text.includes("Config reloaded") || text.includes("Config reload failed")
                        || text.includes("Reloading"));
                if (!isReload) continue;
                parts.push(text + "|" + (msg.count || 1) + "|" + (msg.timestamp || ""));
            }
            return parts.join(";");
        },

        /**
         * Poll GET /api/state until a new reload alert appears, or 15s passes.
         * The alert is not in that payload until the reload handler finishes.
         * @param {string} baselineFp
         * @returns {Promise<"ok"|"fail"|"timeout">}
         */
        async _waitForConfigReloadOk(baselineFp) {
            const deadline = Date.now() + 15000;
            const base = baselineFp || "";
            while (Date.now() < deadline) {
                await new Promise((r) => setTimeout(r, 400));
                try {
                    const res = await fetch("/api/state", { headers: this._authHeaders() });
                    if (!res.ok) continue;
                    const st = await res.json();
                    const msgs = (st.system && st.system.system_alert_msgs) || [];
                    const fp = this._reloadAlertFingerprint(msgs);
                    if (!fp || fp === base) continue;
                    return this._alertSaysReloadDone(msgs) || "ok";
                } catch (e) { /* keep polling */ }
            }
            return "timeout";
        },

        /**
         * @returns {Promise<boolean>}
         */
        async saveAndReload() {
            const problem = this._validate();
            if (problem) {
                this.errorMessage = problem;
                this.infoMessage = "";
                return false;
            }
            this.busy = true;
            this.configReloading = true;
            this.errorMessage = "";
            this.infoMessage = "Saving…";
            let baselineFp = "";
            try {
                const snap = await fetch("/api/state", { headers: this._authHeaders() });
                if (snap.ok) {
                    const st = await snap.json();
                    baselineFp = this._reloadAlertFingerprint((st.system && st.system.system_alert_msgs) || []);
                }
            } catch (e) { /* baseline stays empty */ }
            const droppedIdxs = [];
            for (const dev of this.devices) {
                for (const ch of dev.channels || []) {
                    for (const sig of ch.signals || []) {
                        if (!sig.included && sig.idx != null) droppedIdxs.push(sig.idx);
                    }
                }
            }
            try {
                const res = await fetch("/api/shelly/config", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: "Bearer " + this._token(),
                    },
                    body: JSON.stringify({ devices: this._payload() }),
                });
                if (!res.ok) {
                    await this._reject(res);
                    return false;
                }
                const saved = await res.json().catch(() => ({}));
                this._copyIdx(saved.devices || []);
                if (window.WanOSIncludeUncheck) {
                    window.WanOSIncludeUncheck.dropFavorites(droppedIdxs);
                }
                const reloadRes = await fetch("/api/event", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: "Bearer " + this._token(),
                    },
                    body: JSON.stringify({ type: "CONFIG_RELOAD_REQUESTED", payload: { source: "api" } }),
                });
                if (!reloadRes.ok) {
                    await this._reject(reloadRes);
                    return false;
                }
                this.savedFingerprint = this._fingerprint();
                this.infoMessage = "Saved. Config reloading…";
                const reloadStatus = await this._waitForConfigReloadOk(baselineFp);
                if (reloadStatus === "ok") {
                    this.infoMessage = "Config reload OK";
                } else if (reloadStatus === "fail") {
                    this.errorMessage = "Config reload failed";
                    this.infoMessage = "";
                    return false;
                } else {
                    this.infoMessage = "Saved (reload status not confirmed — refresh if Explorer looks stale)";
                }
                return true;
            } catch (err) {
                this.errorMessage = err.message || "Save failed.";
                this.infoMessage = "";
                return false;
            } finally {
                this.busy = false;
                this.configReloading = false;
            }
        },

        logout() {
            localStorage.removeItem("wanos_jwt");
            window.location.href = "/login.html";
        },

        /**
         * @param {Event} ev
         * @param {string} url
         */
        navAway(ev, url) {
            if (ev && ev.preventDefault) ev.preventDefault();
            this.requestLeave({ type: "href", url: url });
        },

        /**
         * @param {{type: string, url?: string}} action
         */
        requestLeave(action) {
            if (!this.dirty) {
                this.runLeaveAction(action);
                return;
            }
            this.pendingNav = action;
            const modal = document.getElementById("unsaved_changes_modal");
            if (modal && modal.showModal) modal.showModal();
        },

        /**
         * @param {{type: string, url?: string}|null} action
         */
        runLeaveAction(action) {
            if (!action) return;
            this._allowNavigation = true;
            if (action.type === "href" && action.url) window.location.href = action.url;
            else if (action.type === "logout") this.logout();
        },

        cancelUnsavedLeave() {
            this.pendingNav = null;
            const modal = document.getElementById("unsaved_changes_modal");
            if (modal && modal.close) modal.close();
        },

        discardUnsavedLeave() {
            const action = this.pendingNav;
            this.pendingNav = null;
            const modal = document.getElementById("unsaved_changes_modal");
            if (modal && modal.close) modal.close();
            this.runLeaveAction(action);
        },

        async saveUnsavedLeave() {
            const action = this.pendingNav;
            const ok = await this.saveAndReload();
            if (!ok) return;
            this.pendingNav = null;
            const modal = document.getElementById("unsaved_changes_modal");
            if (modal && modal.close) modal.close();
            this.runLeaveAction(action);
        },
    };
}
