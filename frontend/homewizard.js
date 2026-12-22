// --- file: frontend/homewizard.js ---

/**
 * HomeWizard include page (G17 + G17b). Scan does not save.
 * Pair: v2 = button + token; v1 Energy Socket = Local API /api probe (no token).
 * Save writes config_homewizard.auto.yaml, then full CONFIG_RELOAD.
 * G29: uncheck is staged; Save drops idx, name, and History.
 * @returns {object}
 */
function homewizardApp() {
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
        scanned: false,
        busy: false,
        configReloading: false,
        pairingHost: "",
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
            throw new Error(body.error || body.message || ("HTTP " + res.status));
        },

        async loadSaved() {
            this.errorMessage = "";
            try {
                const res = await fetch("/api/homewizard/config", {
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
                this.errorMessage = err.message || "Could not load HomeWizard config.";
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
            return {
                device_id: dev.device_id,
                host: dev.host || "",
                product_type: dev.product_type || "",
                product_name: dev.product_name || "",
                serial: dev.serial || "",
                allowed: !!dev.allowed,
                api: dev.api || "",
                paired: !!dev.paired,
                pairMessage: "",
                seen: fromDisk ? false : true,
                fields: (dev.fields || []).map((fld) => ({
                    field: fld.field,
                    type: fld.type || "sensor",
                    label: fld.label || fld.field,
                    included: !!fld.included,
                    name: fld.name || "",
                    idx: fld.idx == null ? null : fld.idx,
                    offered: true,
                })),
            };
        },

        /**
         * @param {object} dev
         * @returns {string}
         */
        deviceTitle(dev) {
            const named = dev.product_name && String(dev.product_name).trim();
            return named || dev.product_type || dev.device_id || dev.host;
        },

        /**
         * @param {object} dev
         * @returns {string}
         */
        notIncludableReason(dev) {
            return "This product type cannot be included yet.";
        },

        /**
         * @param {object} dev
         * @returns {boolean}
         */
        isV1Device(dev) {
            const api = String((dev && dev.api) || "").toLowerCase();
            if (api === "v1") return true;
            const pt = String((dev && dev.product_type) || "").toUpperCase();
            return pt.indexOf("SKT") >= 0 || pt.indexOf("SOCKET") >= 0;
        },

        /**
         * @param {object[]} found
         */
        _mergeScan(found) {
            /** @type {Map<string, object>} */
            const byId = new Map(this.devices.map((dev) => [dev.device_id, dev]));
            const byHost = new Map(this.devices.map((dev) => [dev.host, dev]));
            const seenIds = new Set();
            for (const row of found || []) {
                const prev = byId.get(row.device_id) || byHost.get(row.host);
                const deviceId = row.device_id || (prev && prev.device_id) || row.host;
                seenIds.add(deviceId);
                const oldFields = new Map(
                    (prev && prev.fields ? prev.fields : []).map((fld) => [fld.field, fld])
                );
                const offered = new Set((row.fields || []).map((fld) => fld.field));
                const names = new Set([...oldFields.keys(), ...offered]);
                const fields = [];
                for (const field of Array.from(names).sort()) {
                    const old = oldFields.get(field);
                    const neu = (row.fields || []).find((fld) => fld.field === field);
                    fields.push({
                        field: field,
                        type: (neu && neu.type) || (old && old.type) || "sensor",
                        label: (neu && neu.label) || field,
                        included: old ? !!old.included : false,
                        name: old && old.name ? old.name : "",
                        idx: old ? old.idx : null,
                        offered: offered.has(field) || !!(old && (old.included || old.idx != null)),
                    });
                }
                byId.set(deviceId, {
                    device_id: deviceId,
                    host: row.host || (prev && prev.host) || "",
                    product_type: row.product_type || (prev && prev.product_type) || "",
                    product_name: row.product_name || (prev && prev.product_name) || "",
                    serial: row.serial || (prev && prev.serial) || "",
                    api: row.api || (prev && prev.api) || "",
                    allowed: row.allowed != null ? !!row.allowed : !!(prev && prev.allowed),
                    paired: row.paired != null ? !!row.paired : !!(prev && prev.paired),
                    pairMessage: (prev && prev.pairMessage) || "",
                    seen: true,
                    fields: fields,
                });
            }
            for (const dev of byId.values()) {
                if (!seenIds.has(dev.device_id)) dev.seen = false;
            }
            this.devices = Array.from(byId.values()).sort((a, b) =>
                String(a.host || "").localeCompare(String(b.host || ""))
            );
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
                const res = await fetch("/api/homewizard/scan", {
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
                this.infoMessage = "Scan found " + n + " HomeWizard device" + (n === 1 ? "" : "s") + ".";
            } catch (err) {
                this.errorMessage = err.message || "Scan failed.";
            } finally {
                this.busy = false;
            }
        },

        /**
         * @param {object} dev
         */
        async pairDevice(dev) {
            this.pairingHost = dev.host;
            this.errorMessage = "";
            const v1Hint = this.isV1Device(dev);
            dev.pairMessage = v1Hint
                ? "Checking Local API..."
                : "Press the button on the device...";
            try {
                const res = await fetch("/api/homewizard/pair", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: "Bearer " + this._token(),
                    },
                    body: JSON.stringify({ host: dev.host }),
                });
                const body = await res.json().catch(() => ({}));
                if (!res.ok || !body.ok) {
                    dev.paired = false;
                    dev.pairMessage = "FAIL: " + (body.error || ("HTTP " + res.status));
                    this.errorMessage = dev.pairMessage;
                    return;
                }
                dev.paired = true;
                dev.product_type = body.product_type || dev.product_type;
                dev.product_name = body.product_name || dev.product_name;
                dev.serial = body.serial || dev.serial;
                dev.api = body.api || (body.token_saved ? "v2" : "v1");
                // Keep device_id = host (stable auto.yaml key).
                dev.allowed = !!body.allowed;
                if (Array.isArray(body.fields) && body.fields.length) {
                    const oldFields = new Map((dev.fields || []).map((fld) => [fld.field, fld]));
                    const merged = [];
                    const seen = new Set();
                    for (const fr of body.fields) {
                        const field = fr.field;
                        seen.add(field);
                        const old = oldFields.get(field);
                        merged.push({
                            field: field,
                            type: fr.type || (old && old.type) || "sensor",
                            label: fr.label || field,
                            included: old ? !!old.included : false,
                            name: old ? (old.name || "") : "",
                            idx: old && old.idx != null ? old.idx : null,
                            offered: true,
                        });
                    }
                    for (const [field, old] of oldFields) {
                        if (seen.has(field)) continue;
                        merged.push(Object.assign({}, old, { offered: false }));
                    }
                    merged.sort((a, b) => String(a.field).localeCompare(String(b.field)));
                    dev.fields = merged;
                }
                if (dev.api === "v1") {
                    dev.pairMessage = "PASS: Local API OK";
                    this.infoMessage = "Local API OK on " + dev.host + ".";
                } else {
                    dev.pairMessage = "PASS: token saved";
                    this.infoMessage = "Paired " + dev.host + ". Scanning fields...";
                    await this.scan("mdns");
                }
            } catch (err) {
                dev.paired = false;
                dev.pairMessage = "FAIL: " + (err.message || "pair failed");
                this.errorMessage = dev.pairMessage;
            } finally {
                this.pairingHost = "";
            }
        },

        /**
         * @param {object} dev
         * @param {object} fld
         */
        async onToggle(dev, fld) {
            if (fld.included) {
                if (!String(fld.name || "").trim()) {
                    fld.name = this.deviceTitle(dev) + " " + (fld.label || fld.field);
                }
                return;
            }
            const guard = window.WanOSIncludeUncheck;
            const ok = guard
                ? await guard.guardUncheck(fld.idx, fld.name, this._token())
                : true;
            if (!ok) {
                fld.included = true;
            }
        },

        /**
         * @param {object[]} saved
         */
        _copyIdx(saved) {
            const byId = new Map((saved || []).map((dev) => [dev.device_id, dev]));
            for (const dev of this.devices) {
                const fresh = byId.get(dev.device_id);
                if (!fresh) continue;
                for (const fld of dev.fields || []) {
                    const freshFld = (fresh.fields || []).find((row) => row.field === fld.field);
                    if (freshFld) {
                        fld.idx = freshFld.idx == null ? null : freshFld.idx;
                        if (!fld.included) fld.name = "";
                    }
                }
            }
        },

        /** @returns {string} */
        _fingerprint() {
            const lines = [];
            for (const dev of this.devices) {
                for (const fld of dev.fields || []) {
                    lines.push([
                        dev.device_id,
                        dev.host || "",
                        fld.field,
                        fld.included ? "1" : "0",
                        String(fld.name || "").trim(),
                    ].join("\t"));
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
                product_type: dev.product_type || "",
                product_name: dev.product_name || "",
                serial: dev.serial || "",
                api: dev.api || "",
                fields: (dev.fields || []).map((fld) => ({
                    field: fld.field,
                    type: fld.type || "sensor",
                    name: String(fld.name || "").trim(),
                    included: !!fld.included,
                })),
            }));
        },

        /** @returns {string} */
        _validate() {
            for (const dev of this.devices) {
                for (const fld of dev.fields || []) {
                    if (fld.included && !String(fld.name || "").trim()) {
                        return dev.host + " " + fld.field + ": name is required";
                    }
                    if (fld.included && !dev.allowed) {
                        return dev.host + ": product type not includable yet";
                    }
                    if (fld.included && !dev.paired) {
                        return dev.host + ": pair before including fields";
                    }
                }
            }
            return "";
        },

        /** @returns {{Authorization: string}} */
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
                for (const fld of dev.fields || []) {
                    if (!fld.included && fld.idx != null) droppedIdxs.push(fld.idx);
                }
            }
            try {
                const res = await fetch("/api/homewizard/config", {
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
