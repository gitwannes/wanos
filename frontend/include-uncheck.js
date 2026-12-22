// --- file: frontend/include-uncheck.js ---
/**
 * G29 include-page uncheck guard.
 * Checkbox click asks the server for blocks and History. Save does the remove.
 */
(function () {
    "use strict";

    /**
     * @param {number|null|undefined} idx
     * @param {string} name
     * @param {string} token
     * @returns {Promise<boolean>} true when the uncheck may stay staged
     */
    async function guardUncheck(idx, name, token) {
        if (idx == null || idx === "") {
            return true;
        }
        const res = await fetch("/api/include/uncheck-preview", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                Authorization: "Bearer " + (token || ""),
            },
            body: JSON.stringify({ idx: Number(idx), name: String(name || "") }),
        });
        const body = await res.json().catch(() => ({}));
        if (!res.ok) {
            window.alert(body.error || ("Uncheck preview failed (HTTP " + res.status + ")."));
            return false;
        }
        if (body.blocked) {
            window.alert(body.block_text || "Cannot remove this device.");
            return false;
        }
        if (body.history_text) {
            return window.confirm(body.history_text);
        }
        return true;
    }

    /**
     * Drop removed idxs from this browser's History favorites.
     * @param {Array<number|string>} idxs
     */
    function dropFavorites(idxs) {
        const drop = new Set(
            (idxs || [])
                .map((x) => Number(x))
                .filter((x) => Number.isFinite(x))
        );
        if (!drop.size) {
            return;
        }
        try {
            const raw = JSON.parse(localStorage.getItem("wanos_history_favorites") || "[]");
            if (!Array.isArray(raw)) {
                return;
            }
            const next = raw.filter((x) => !drop.has(Number(x)));
            localStorage.setItem("wanos_history_favorites", JSON.stringify(next));
        } catch (err) {
            /* favorites are best-effort on this browser */
        }
    }

    window.WanOSIncludeUncheck = { guardUncheck, dropFavorites };
})();
