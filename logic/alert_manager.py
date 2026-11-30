# --- file: logic/alert_manager.py ---
import uuid
from datetime import datetime
from typing import Any, Optional, Set, Tuple
from core.models import SystemState


class AlertManager:
    """
    Centralized UI Notification Engine.
    Handles timestamping, deduplication, and severity classification for banner + bell.
    Banner = critical only; error/warning/success/info are bell-only.
    """

    @staticmethod
    def process_alert(
        state: SystemState,
        *msgs: Optional[str],
        domain: str = "system",
        integration: Optional[str] = None,
        kind: Optional[str] = None,
        dedupe_id: Optional[str] = None,
    ) -> Tuple[bool, Set[str]]:
        """
        Safely timestamps, deduplicates, and structures UI alerts into routing dictionaries.
        Auto-classifies severity based on emojis / keywords to maintain backwards compatibility
        with all existing alert strings across the architecture.

        UI levels: critical (banner + bell), error / warning / success / info (bell only).
        Optional integration/kind (G14) tag disable rows for live READY, DISABLED chips.
        Optional dedupe_id (C46) matches one episode instead of the message text, so the
        same words can open a new row after the previous episode closed.
        Returns (state_changed: bool, changed_domains: Set[str])
        """
        changed = False
        domains: Set[str] = set()

        for raw_msg in msgs:
            if not raw_msg:
                continue

            # Auto-classify severity and strip visual indicators for clean JSON delivery.
            # Order matters: CRITICAL / 🚨 before ERROR so banner emergencies stay critical;
            # ERROR before bare 🔴 so connection-transition alerts can be bell-only.
            level = "info"
            clean_msg = raw_msg
            upper_msg = raw_msg.upper()

            if "🚨" in raw_msg or "CRITICAL" in upper_msg:
                level = "critical"
                clean_msg = clean_msg.replace("🔴", "").replace("🚨", "")
                clean_msg = clean_msg.replace("CRITICAL:", "").replace("CRITICAL", "")
            elif "ERROR:" in upper_msg:
                # Explicit ERROR: prefix → bell-only (banner is critical-only).
                level = "error"
                for token in ("ERROR:", "Error:", "error:"):
                    clean_msg = clean_msg.replace(token, "")
                clean_msg = clean_msg.replace("🔴", "")
            elif "🔴" in raw_msg:
                level = "critical"
                clean_msg = clean_msg.replace("🔴", "")
            elif "🟡" in raw_msg or "⚠️" in raw_msg:
                level = "warning"
                clean_msg = clean_msg.replace("🟡", "").replace("⚠️", "")
            elif "🟢" in raw_msg or "SUCCESS" in upper_msg:
                level = "success"
                clean_msg = clean_msg.replace("🟢", "").replace("SUCCESS:", "").replace("SUCCESS", "")

            # Strip out common UI formatting emojis so the text looks perfectly clean in the toast notification
            for emoji in ["⚪", "🔵", "ℹ️", "🧹", "🔄", "🚀", "⏳"]:
                clean_msg = clean_msg.replace(emoji, "")

            clean_msg = clean_msg.strip()

            now = datetime.now()
            # UI bell short stamp; produced_at matches wanos.log line time (C12 follow-up)
            timestamp: str = now.strftime("%d %b %H:%M:%S")
            produced_at: str = now.strftime("%Y-%m-%d %H:%M:%S")
            msg_handled = False

            # Prevent spam & increment counter.
            # Default: same message text. C46 passes dedupe_id so a later episode
            # with the same words becomes a new row instead of bumping the old one.
            for existing in state.system.system_alert_msgs:
                if dedupe_id:
                    same = existing.get("dedupe_id") == dedupe_id
                else:
                    same = (
                        existing.get("message") == clean_msg
                        and not existing.get("dedupe_id")
                    )
                if not same:
                    continue
                existing["count"] = existing.get("count", 1) + 1
                existing["timestamp"] = timestamp  # Refresh UI time on re-occurrence
                existing["produced_at"] = produced_at
                if integration:
                    existing["integration"] = integration
                if kind:
                    existing["kind"] = kind
                changed = True
                domains.add(domain)
                msg_handled = True
                break

            # Brand new message: Append as structured dictionary!
            if not msg_handled:
                entry: dict[str, Any] = {
                    "id": str(uuid.uuid4())[:8],
                    "level": level,
                    "message": clean_msg,
                    "timestamp": timestamp,
                    "produced_at": produced_at,
                    "count": 1,
                }
                if integration:
                    entry["integration"] = integration
                if kind:
                    entry["kind"] = kind
                if dedupe_id:
                    entry["dedupe_id"] = dedupe_id
                state.system.system_alert_msgs.append(entry)
                changed = True
                domains.add(domain)

        return changed, domains

    @staticmethod
    def dismiss_alert(state: SystemState, alert_id: str) -> bool:
        """Removes a specific alert by its UUID."""
        original_len = len(state.system.system_alert_msgs)
        state.system.system_alert_msgs = [
            msg for msg in state.system.system_alert_msgs
            if msg.get("id") != alert_id
        ]
        return len(state.system.system_alert_msgs) != original_len

    @staticmethod
    def clear_non_critical(state: SystemState) -> bool:
        """Wipes success/info/warning/error alerts, leaving only banner-critical entries."""
        original_len = len(state.system.system_alert_msgs)
        state.system.system_alert_msgs = [
            msg for msg in state.system.system_alert_msgs
            if msg.get("level") == "critical"
        ]
        return len(state.system.system_alert_msgs) != original_len
