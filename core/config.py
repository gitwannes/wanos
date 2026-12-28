# --- file: core/config.py ---
import os
import yaml
from pathlib import Path
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict, Discriminator, Tag
from typing import Optional, Dict, List, Union, Any, Tuple, Annotated, Literal
from dotenv import load_dotenv

class WeatherConfig(BaseModel):
    idx: int
    name: str
    location: str
    poll_interval_mins: int
    # Local wall-clock gate for the once-daily sun/schedule refresh (default ≥ 03:30).
    # Daily refresh waits until this time after midnight so OWM returns today's sunrise/sunset.
    sun_refresh_hour: int = 3
    sun_refresh_minute: int = 30
    api_key: Optional[str] = None


class MQTTConfig(BaseModel):
    broker_host: str
    port: int
    username: Optional[str] = None
    password: Optional[str] = None


class WanosConfig(BaseModel):
    """Internal broker configuration block."""
    mqtt: MQTTConfig


class GPIOInputNode(BaseModel):
    idx: Optional[int] = None
    name: Optional[str] = None
    pin: int
    type: str  # "door", "fluid", "energy"


class SHT11SensorNode(BaseModel):
    idx: int
    name: str
    pin_d: int
    pin_c: int


class PinMappingConfig(BaseModel):
    # ⚡ Explicit Semantic Hardware Keys directly mapping to config_hardware.yaml
    safety_gpio: int
    ir_relais: int
    sauna_relais_phase_U: int
    sauna_relais_phase_V: int
    sauna_relais_phase_W: int


class SaunaRuntimeConfig(BaseModel):
    default_sauna_setpoint: int
    min_temp: int
    max_temp: int
    kp: float
    ki: float
    kd: float
    # Warm-end PID setpoint bias (C) when outside >= setpoint_bias_outside_warm_c (C45).
    # Linear schedule to setpoint_bias_cold at setpoint_bias_outside_cold_c; see sauna-ir.md §3.8.
    setpoint_bias: float
    # Outside °C at warm end of bias schedule (default 19 -> setpoint_bias).
    setpoint_bias_outside_warm_c: float = 19.0
    # Outside °C at cold end of bias schedule (default 0 -> setpoint_bias_cold).
    setpoint_bias_outside_cold_c: float = 0.0
    # Bias (C) at cold-end outside temp (default +1.0).
    setpoint_bias_cold: float = 1.0
    # Applied when outside_temp is missing at SAUNA_ON (C45 lock: 0.0).
    setpoint_bias_missing: float = 0.0
    default_timer: int
    # Max age of door CLOSED before SAUNA_ON is blocked (null closed_since also blocks).
    door_closed_max_mins: int = 5
    timer_offset_temp: float
    # Sauna software PWM Hz. 0.5 => period 2 s => 1% MOD = 20 ms = 1 full 50 Hz sinus
    # (matches zero-crossing SSR quantum). Override in config.yaml if needed.
    pwm_freq: float = 0.5


class IRRuntimeConfig(BaseModel):
    min_time_mins: int
    max_time_mins: int
    default_time_mins: int = 7
    default_ir_modulation: int


class BathroomConfig(BaseModel):
    vent_min_runtime_mins: int


class AutoOffDevicesConfig(BaseModel):
    """Auto-off timers in automations.auto.yaml (`auto_off_devices:`)."""
    default_auto_off_minutes: int = 300
    managed_auto_off: List[str] = Field(default_factory=list)
    default_pertype_auto_off_minutes: Dict[str, int] = Field(default_factory=dict)
    auto_off_delays: Dict[str, int] = Field(default_factory=dict)

    @field_validator("auto_off_delays", "default_pertype_auto_off_minutes", mode="before")
    @classmethod
    def coerce_map_keys(cls, value: Any) -> Any:
        if not isinstance(value, dict):
            return value
        return {str(k): int(v) for k, v in value.items()}


class BlindsConfig(BaseModel):
    default_travel_time_secs: int = 35
    travel_times: Dict[str, int] = Field(default_factory=dict)

    @field_validator("travel_times", mode="before")
    @classmethod
    def coerce_travel_keys(cls, value: Any) -> Any:
        if not isinstance(value, dict):
            return value
        return {str(k): int(v) for k, v in value.items()}


class BlindsScheduleConfig(BaseModel):
    morning_open_earliest: str
    morning_open_latest: str
    evening_close_earliest: str
    evening_close_latest: str


class TwilightScheduleConfig(BaseModel):
    evening_off_time: str
    morning_on_time: str


class EnvironmentalScheduleConfig(BaseModel):
    blinds: BlindsScheduleConfig
    twilight: TwilightScheduleConfig


class RFXComSettings(BaseModel):
    """Configuration for the physical USB RFXCOM transceiver."""
    serial_port: str


class NativeRFXConfig(BaseModel):
    name: str
    virtual_idx: int
    protocol: str
    on_id: str
    off_id: str


# B9A: compare operators for device_state conditions / numeric When (no hysteresis).
COMPARE_OPS = frozenset({"==", "!=", ">", ">=", "<", "<="})
# Schema attribute names for temp_hum (RAM keys are temp / hum).
TEMP_HUM_ATTRIBUTES = frozenset({"temperature", "humidity"})


class TriggerConfig(BaseModel):
    """Automation trigger — device refs use entity_id only (no numeric idx)."""
    model_config = ConfigDict(extra="forbid")

    entity_id: Optional[str] = None
    state: Optional[str] = None
    event: Optional[str] = None
    # B9A numeric When: op + optional temp_hum attribute; state holds threshold.
    op: Optional[str] = None
    attribute: Optional[str] = None

    @field_validator("state", mode="before")
    @classmethod
    def _coerce_state(cls, v: Any) -> Any:
        # YAML 1.1: unquoted ON/OFF/Yes/No become bool — restore device states.
        if isinstance(v, bool):
            return "ON" if v else "OFF"
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return str(v)
        return v

    @field_validator("op", mode="before")
    @classmethod
    def _coerce_op(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        s = str(v).strip()
        return s if s in COMPARE_OPS else s

    @field_validator("attribute", mode="before")
    @classmethod
    def _coerce_attribute(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        s = str(v).strip().lower()
        return s if s else None


class ConditionGroupConfig(BaseModel):
    """B4/H4 nested Logic group (and / or / not)."""
    model_config = ConfigDict(extra="forbid")

    op: Literal["and", "or", "not"]
    children: List["ConditionNode"] = Field(default_factory=list)

    @model_validator(mode="after")
    def _validate_group(self) -> "ConditionGroupConfig":
        from core.condition_tree import validate_group_node

        err = validate_group_node(self.model_dump(by_alias=True), path="group")
        if err:
            raise ValueError(err)
        return self


def _condition_discriminator(v: Any) -> str:
    if isinstance(v, dict):
        if v.get("type") in ("device_state", "time_of_day", "event"):
            return "leaf"
        op = str(v.get("op") or "").strip().lower()
        if op in ("and", "or", "not") and isinstance(v.get("children"), list):
            return "group"
        return "leaf"
    if isinstance(v, ConditionGroupConfig):
        return "group"
    return "leaf"


ConditionNode = Annotated[
    Union[
        Annotated["ConditionConfig", Tag("leaf")],
        Annotated[ConditionGroupConfig, Tag("group")],
    ],
    Discriminator(_condition_discriminator),
]


class ConditionConfig(BaseModel):
    """Automation condition — device refs use entity_id only (no numeric idx)."""
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    type: str
    entity_id: Optional[str] = None
    # B19 event Compare — catalog UUID (type == "event").
    event: Optional[str] = None
    # Optional for event Compares; required for device_state / time_of_day.
    condition_is: Optional[str] = Field(default=None, alias="is")
    # B9A: compare op (default equality) + optional temp_hum attribute.
    op: Optional[str] = None
    attribute: Optional[str] = None
    # B14 H1: sustained-for — YAML key ``for`` (HH:MM:SS). Level hold while armed (not edge-cross).
    for_duration: Optional[str] = Field(default=None, alias="for")

    @field_validator("condition_is", mode="before")
    @classmethod
    def _coerce_is(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        if isinstance(v, bool):
            return "ON" if v else "OFF"
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return str(v)
        return v

    @field_validator("op", mode="before")
    @classmethod
    def _coerce_op(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        return str(v).strip()

    @field_validator("attribute", mode="before")
    @classmethod
    def _coerce_attribute(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        s = str(v).strip().lower()
        return s if s else None

    @field_validator("for_duration", mode="before")
    @classmethod
    def _coerce_for_duration(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        return str(v).strip()

    @model_validator(mode="after")
    def _validate_for_duration(self) -> "ConditionConfig":
        if self.for_duration is None:
            return self
        from core.duration_hhmmss import parse_hhmmss

        parse_hhmmss(self.for_duration)
        return self


ConditionGroupConfig.model_rebuild()


class ActionEndConfig(BaseModel):
    """B14 Set-for end Set (same device as parent action; no entity_id)."""
    model_config = ConfigDict(extra="forbid")

    state: Optional[str] = None
    preset: Optional[str] = None
    bri: Optional[int] = None
    xy: Optional[List[float]] = None
    volume: Optional[int] = None
    station: Optional[str] = None
    app: Optional[str] = None
    # Hue only: keep ON but restore bri/xy captured at schedule time.
    color_mode: Optional[Literal["revert"]] = None

    @field_validator("state", mode="before")
    @classmethod
    def _coerce_state(cls, v: Any) -> Any:
        if isinstance(v, bool):
            return "ON" if v else "OFF"
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return str(v)
        return v

    @field_validator("color_mode", mode="before")
    @classmethod
    def _coerce_color_mode(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        s = str(v).strip().lower()
        return s if s else None


class ActionConfig(BaseModel):
    """Automation action — device refs use entity_id only (no numeric idx)."""
    model_config = ConfigDict(extra="forbid")

    entity_id: Optional[str] = None
    state: Optional[str] = None
    event: Optional[str] = None
    target: Optional[str] = None
    scene: Optional[str] = None
    preset: Optional[str] = None
    bri: Optional[int] = None
    xy: Optional[List[float]] = None
    volume: Optional[int] = None  # Sonos
    station: Optional[str] = None  # Sonos
    app: Optional[str] = None  # LG webOS catalog key (G16)
    # B14: Set for x time / Set after x time (H2 ≡ after).
    timing: Optional[Literal["for", "after"]] = None
    duration: Optional[str] = None  # HH:MM:SS
    end: Optional[ActionEndConfig] = None

    @field_validator("state", mode="before")
    @classmethod
    def _coerce_state(cls, v: Any) -> Any:
        if isinstance(v, bool):
            return "ON" if v else "OFF"
        # Blinds position % and other numeric states arrive as YAML ints.
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return str(v)
        return v

    @field_validator("timing", mode="before")
    @classmethod
    def _coerce_timing(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        s = str(v).strip().lower()
        return s if s else None

    @field_validator("duration", mode="before")
    @classmethod
    def _coerce_duration(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        return str(v).strip()

    @model_validator(mode="after")
    def _validate_timing(self) -> "ActionConfig":
        from core.duration_hhmmss import parse_hhmmss

        if self.timing is None:
            if self.duration is not None or self.end is not None:
                raise ValueError("duration/end require timing: for|after.")
            return self
        if self.timing not in ("for", "after"):
            raise ValueError("timing must be for|after.")
        if self.entity_id is None:
            raise ValueError("timed Set requires entity_id.")
        parse_hhmmss(self.duration)
        if self.timing == "for":
            if self.end is None or (
                self.end.state is None
                and self.end.preset is None
                and self.end.bri is None
                and self.end.xy is None
                and self.end.volume is None
                and self.end.station is None
                and self.end.app is None
            ):
                object.__setattr__(self, "end", ActionEndConfig(state="OFF"))
        elif self.end is not None:
            raise ValueError("end is only valid with timing: for.")
        return self


class BranchConfig(BaseModel):
    """B19 If / Else-if branch (first-match). B22: optional ``then`` xor ``actions``. Bare Else retired 2026-08-21."""
    model_config = ConfigDict(extra="forbid")

    when: str  # if | else_if
    conditions: Optional[List[ConditionNode]] = None
    actions: Optional[List[ActionConfig]] = None
    then: Optional["ThenBlockConfig"] = None
    label: Optional[str] = None

    @field_validator("when")
    @classmethod
    def _when_if_elif_only(cls, v: str) -> str:
        w = str(v or "").strip()
        if w not in ("if", "else_if"):
            raise ValueError("Branch when must be if|else_if (bare else is retired).")
        return w

    @model_validator(mode="after")
    def _actions_xor_then(self) -> "BranchConfig":
        has_then = self.then is not None
        acts = self.actions or []
        if has_then and acts:
            raise ValueError("Branch cannot have both then and actions.")
        if not has_then and self.actions is None:
            object.__setattr__(self, "actions", [])
        return self


class ThenBlockConfig(BaseModel):
    """B22 nested If/Do chain under top-level If/Then (+ optional leading/trailing actions)."""
    model_config = ConfigDict(extra="forbid")

    branches: List[BranchConfig] = Field(default_factory=list)
    leading_actions: Optional[List[ActionConfig]] = None
    trailing_actions: Optional[List[ActionConfig]] = None


BranchConfig.model_rebuild()
ThenBlockConfig.model_rebuild()


class AutomationRuleConfig(BaseModel):
    # Stable per-rule identity used by Blocky CRUD.
    # Expanded X1 engine clones use runtime-only ids like "<id>#on"/"<id>#off".
    id: Optional[str] = None

    name: str
    # B10B: per-rule enable (engine skips when False). Missing YAML → True.
    enabled: bool = True
    # B14 H3: rule-level cooldown after successful actions (HH:MM:SS).
    cooldown: Optional[str] = None
    # Deprecated pre-B10B dashboard flags — ignored at runtime (confirm/dashboard live on events:).
    # Kept optional so old YAML / migrator input still validates until cutover strips them.
    scene: bool = False
    require_confirmation: bool = False
    # B19: branch rules have no authoring trigger. Flat/legacy expand still uses trigger+actions.
    trigger: Optional[Union[TriggerConfig, List[TriggerConfig]]] = None
    branches: Optional[List[BranchConfig]] = None
    conditions: Optional[List[ConditionConfig]] = None
    actions: Optional[List[ActionConfig]] = None

    @field_validator("cooldown", mode="before")
    @classmethod
    def _coerce_cooldown(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        return str(v).strip()

    @model_validator(mode="after")
    def _validate_cooldown(self) -> "AutomationRuleConfig":
        if self.cooldown is None:
            return self
        from core.duration_hhmmss import parse_hhmmss

        parse_hhmmss(self.cooldown)
        return self


def _expand_branched_automations_for_engine(raw_automations: Any) -> List[dict]:
    """
    Dual-read expand for the engine (Phase 6A):
    v2 cases, Y1 on/off, and flat → flat AutomationRuleConfig list.
    """
    from core.automations_schema_v2 import expand_automations_for_engine
    return expand_automations_for_engine(raw_automations)


def _srgb_channel_to_linear(c: float) -> float:
    return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else (c / 12.92)


def rgb_bytes_to_xy(r: int, g: int, b: int) -> List[float]:
    """
    sRGB 0-255 -> CIE xy using the same Wide-RGB / Hue matrix as frontend hexToXY.
    """
    rl = _srgb_channel_to_linear(max(0, min(255, int(r))) / 255.0)
    gl = _srgb_channel_to_linear(max(0, min(255, int(g))) / 255.0)
    bl = _srgb_channel_to_linear(max(0, min(255, int(b))) / 255.0)

    X = rl * 0.664511 + gl * 0.154324 + bl * 0.162028
    Y = rl * 0.283881 + gl * 0.668433 + bl * 0.047685
    Z = rl * 0.000088 + gl * 0.072310 + bl * 0.986039
    s = X + Y + Z
    if s <= 0:
        return [0.3127, 0.3290]
    return [round(X / s, 4), round(Y / s, 4)]


def _parse_preset_rgb(value: Any) -> Tuple[int, int, int]:
    """
    Accept:
      - "#FF8C00" / "FF8C00"
      - ["#FF8C00"]
      - [255, 140, 0]
    """
    if isinstance(value, str):
        h = value.strip().lstrip("#")
        if len(h) != 6:
            raise ValueError(f"rgb hex must be 6 digits, got {value!r}")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

    if isinstance(value, list):
        if len(value) == 1 and isinstance(value[0], str):
            return _parse_preset_rgb(value[0])
        if len(value) == 3:
            try:
                r, g, b = (int(value[0]), int(value[1]), int(value[2]))
            except (TypeError, ValueError) as e:
                raise ValueError(f"rgb triple must be three integers, got {value!r}") from e
            for c in (r, g, b):
                if c < 0 or c > 255:
                    raise ValueError(f"rgb channel out of range 0-255: {value!r}")
            return r, g, b

    raise ValueError(
        "rgb must be \"#RRGGBB\", [\"#RRGGBB\"], or [r, g, b] with 0-255 ints"
    )


class HuePresetConfig(BaseModel):
    """
    Hue scene/button preset. Author with xy and/or rgb; runtime always has xy.

    Accepted colour forms (exactly one of xy or rgb):
      xy: [0.5958, 0.3881]
      rgb: "#FF8C00"
      rgb: [255, 140, 0]
    """
    name: str
    bri: int
    xy: Optional[List[float]] = None
    rgb: Optional[Union[str, List[Any]]] = None

    @model_validator(mode="before")
    @classmethod
    def _strip_duplicate_colour_keys(cls, data: Any) -> Any:
        """YAML must author one of xy/rgb; tolerate legacy rows that persisted both (rgb wins)."""
        if not isinstance(data, dict):
            return data
        if data.get("rgb") is not None and data.get("xy") is not None:
            cleaned = dict(data)
            cleaned.pop("xy", None)
            return cleaned
        return data

    @model_validator(mode="after")
    def _normalize_colour(self) -> "HuePresetConfig":
        has_xy = self.xy is not None
        has_rgb = self.rgb is not None
        if has_xy and has_rgb:
            raise ValueError("preset must set only one of xy or rgb")
        if not has_xy and not has_rgb:
            raise ValueError("preset requires xy or rgb")

        if has_rgb:
            r, g, b = _parse_preset_rgb(self.rgb)
            self.xy = rgb_bytes_to_xy(r, g, b)
            self.rgb = f"#{r:02X}{g:02X}{b:02X}"
        else:
            if not isinstance(self.xy, list) or len(self.xy) != 2:
                raise ValueError("xy must be [x, y]")
            self.xy = [float(self.xy[0]), float(self.xy[1])]
            if self.xy[0] + self.xy[1] > 1.0 + 1e-6:
                raise ValueError(f"invalid CIE xy (x+y must be <= 1): {self.xy}")

        return self


class HueConfig(BaseModel):
    bridge_ip: str
    application_key: Optional[str] = None
    device_map: Dict[int, str] = Field(default_factory=dict)
    group_map: Dict[int, str] = Field(default_factory=dict)
    scene_map: Dict[str, str] = Field(default_factory=dict)
    presets: Dict[str, HuePresetConfig] = Field(default_factory=dict)


class EpsonConfig(BaseModel):
    ip_address: str


class LgDeviceNode(BaseModel):
    """One LG TV entry in device_map (idx → name)."""
    name: str = "LG TV"


class LgAppNode(BaseModel):
    """Fixed app catalog entry: Blockly key → webOS launcher id."""
    label: str
    id: str  # webOS application id


class PcWolConfig(BaseModel):
    """C47 Admin PC Wake-on-LAN — host/MAC/threshold live in config.yaml, not UI literals."""
    host: str  # PC LAN IPv4 (DHCP reservation)
    mac: str  # PC NIC MAC for the magic packet
    iface: str  # Pi NIC used for neighbour lookup (ignore other ifaces, e.g. wlan0)
    off_watts: float = 10.0  # Below this PC W, show low-power warning


class LgConfig(BaseModel):
    """LG webOS TV bridge (G16) — host/MAC/apps in home pack; key file outside repo."""
    host: str
    mac: str = ""  # Wake-on-LAN; required for cold ON
    # Optional override; default ~/.config/wanos/lg_webos_client_keys.json
    client_key_file: Optional[str] = None
    wol_wait_secs: float = 8.0
    poll_secs: float = 10.0
    poll_fast_secs: float = 2.5
    poll_fast_window_secs: float = 30.0
    device_map: Dict[int, LgDeviceNode] = Field(default_factory=dict)
    apps: Dict[str, LgAppNode] = Field(default_factory=dict)


class HomeWizardMetricNode(BaseModel):
    """One curated HomeWizard measurement field -> WanOS idx (legacy G10 flat map)."""
    host: str  # Device LAN IP
    field: str  # API key (power_w) or external.<type> (external.gas_meter)
    name: str
    type: str = "sensor"  # power | energy | fluid | sensor


class HomeWizardFieldNode(BaseModel):
    """One optional measurement field on a HomeWizard host (G17). G29 drops idx on untick+Save."""
    model_config = ConfigDict(extra="ignore")
    name: str = ""
    type: str = "sensor"  # power | energy | fluid | sensor
    included: bool = False
    idx: Optional[int] = None


class HomeWizardDeviceNode(BaseModel):
    """One HomeWizard host, keyed by host IP (or serial when known) in the include file."""
    model_config = ConfigDict(extra="ignore")
    host: str = ""
    product_type: str = ""
    product_name: str = ""
    serial: str = ""
    # v1 = Energy Socket Local API (no token); v2 = bearer HTTPS (P1 / kWh).
    api: str = ""
    fields: Dict[str, HomeWizardFieldNode] = Field(default_factory=dict)

    @field_validator("fields", mode="before")
    @classmethod
    def _field_keys(cls, value: Any) -> Any:
        if isinstance(value, dict):
            return {str(k): v for k, v in value.items()}
        return value


class HomeWizardConfig(BaseModel):
    """HomeWizard Energy Local API v2 — include map in config_homewizard.auto.yaml (G17)."""
    model_config = ConfigDict(extra="ignore")
    poll_secs: float = 60.0
    # Optional override; default ~/.config/wanos/homewizard_tokens.json
    token_file: Optional[str] = None
    # G17 host-centric include map (preferred).
    devices: Dict[str, HomeWizardDeviceNode] = Field(default_factory=dict)
    # Legacy flat map — only used to migrate into devices; ignored when devices is non-empty.
    device_map: Dict[int, HomeWizardMetricNode] = Field(default_factory=dict)


class WaterLinkConfig(BaseModel):
    """Water-Link portal cumulative meter (G24) — secrets in .env WATERLINK_*."""
    meter_id: str = ""
    poll_interval_hours: float = 6.0
    idx: int = 82001  # home pack; do not hardcode in bridge logic beyond this default
    name: str = "Water-Link m\u00b3"


class ShellySignalNode(BaseModel):
    """One optional signal on a Shelly switch channel (G27). G29 drops idx on untick+Save."""
    model_config = ConfigDict(extra="ignore")
    name: str = ""
    included: bool = False
    idx: Optional[int] = None


class ShellyChannelNode(BaseModel):
    """switch:N. Signal keys are relay, power, energy, voltage, frequency, current, temperature."""
    model_config = ConfigDict(extra="ignore")
    signals: Dict[str, ShellySignalNode] = Field(default_factory=dict)

    @field_validator("signals", mode="before")
    @classmethod
    def _signal_keys(cls, value: Any) -> Any:
        if isinstance(value, dict):
            return {str(k): v for k, v in value.items()}
        return value


class ShellyDeviceNode(BaseModel):
    """One Gen2+ Shelly, keyed by the device id Shelly.GetDeviceInfo returns."""
    model_config = ConfigDict(extra="ignore")
    host: str = ""
    mac: str = ""
    model: str = ""
    app: str = ""
    gen: int = 0
    fw: str = ""
    name: Optional[str] = None
    auth_en: bool = False
    channels: Dict[str, ShellyChannelNode] = Field(default_factory=dict)

    @field_validator("channels", mode="before")
    @classmethod
    def _channel_keys(cls, value: Any) -> Any:
        if isinstance(value, dict):
            return {str(k): v for k, v in value.items()}
        return value

    @field_validator("name", mode="before")
    @classmethod
    def _blank_name(cls, value: Any) -> Any:
        if value is None:
            return None
        text = str(value).strip()
        return text or None


class ShellyConfig(BaseModel):
    """Local Shelly Gen2+ include map (G27). File is config_shelly.auto.yaml."""
    model_config = ConfigDict(extra="ignore")
    poll_secs: float = 60.0
    devices: Dict[str, ShellyDeviceNode] = Field(default_factory=dict)


class SonosDeviceNode(BaseModel):
    ip: str
    name: str


class SonosConfig(BaseModel):
    max_volume: int = 70
    device_map: Dict[int, SonosDeviceNode] = Field(default_factory=dict)
    stations: Dict[str, str] = Field(default_factory=dict)


class OnkyoDeviceNode(BaseModel):
    ip: str
    name: str
    legacy: bool = False  # ⚡ Flag to enable the legacy 2012 malformed packet dialect and strict TCP pacing


class OnkyoConfig(BaseModel):
    max_volume: int = 60
    device_map: Dict[int, OnkyoDeviceNode] = Field(default_factory=dict)


class ZwaveConfig(BaseModel):
    """Configuration mapping for the Z-Wave JS UI hardware stick and node map."""
    model_config = ConfigDict(extra="ignore")

    usb_path: str
    mqtt_prefix: str = "zwave"  # ⚡ Global prefix for dynamic MQTT routing
    device_map: Dict[int, str] = Field(default_factory=dict)


class AuthConfig(BaseModel):
    shared_pin: str
    admin_pin: str
    user_pin: str
    secret_key: str
    cookie_expiry_days: int
    ban_timeout_mins: int
    user_token: str
    kiosk_token: str


class HardwareLinksConfig(BaseModel):
    """Maps switches to linked hardware (e.g. power meters flushed to 0W on OFF). Keys/values are entity_ids."""
    power_meters: Dict[str, str] = Field(default_factory=dict)

    @field_validator("power_meters", mode="before")
    @classmethod
    def coerce_str_keys(cls, value: Any) -> Any:
        if not isinstance(value, dict):
            return value
        return {str(k): str(v) for k, v in value.items()}


class HistoryRetentionConfig(BaseModel):
    hires_days: int = 7
    actuator_events_days: int = 61
    hourly_days: int = 31
    daily_days: int = 365


class HistorySampleConfig(BaseModel):
    kwh_step_wh: float = 100.0
    water_step_l: float = 1.0
    zwave_min_interval_secs: float = 60.0
    climate_temp_deadband: float = 0.5
    climate_hum_deadband: float = 2.0
    climate_max_interval_secs: float = 300.0


class HistoryConfig(BaseModel):
    """Sensor / utility time-series history (see docs/sensor_history.md)."""
    timezone: str = "Europe/Brussels"
    retention: HistoryRetentionConfig = Field(default_factory=HistoryRetentionConfig)
    sample: HistorySampleConfig = Field(default_factory=HistorySampleConfig)
    tracked_entities: List[str] = Field(default_factory=lambda: [
        "sensor.energy.kwh_meter",
        "sensor.fluid.koud_water",
        "sensor.fluid.warm_water",
        "sensor.power.pc_power",
        "sensor.power.pc_monitors_power",
    ])


class AppConfig(BaseModel):
    version: str
    wanos: WanosConfig
    rfxcom: Optional[RFXComSettings] = None
    hue: Optional[HueConfig] = None
    epson: Optional[EpsonConfig] = None
    lg: Optional[LgConfig] = None
    pc_wol: Optional[PcWolConfig] = None
    homewizard: Optional[HomeWizardConfig] = None
    waterlink: Optional[WaterLinkConfig] = None
    shelly: Optional[ShellyConfig] = None
    sonos: Optional[SonosConfig] = None
    onkyo: Optional[OnkyoConfig] = None
    zwave: Optional[ZwaveConfig] = None
    deviceexplorer_hide: List[str] = Field(default_factory=list)  # entity_ids soft-hidden from Explorer/History/Blocky pickers
    # D3: entity_id → true when WanOS must not outbound-switch (Explorer / automations / auto-off / timed Set)
    device_switch_readonly: Dict[str, bool] = Field(default_factory=dict)
    hardware_links: Optional[HardwareLinksConfig] = None
    history: HistoryConfig = Field(default_factory=HistoryConfig)
    auth: AuthConfig
    pins: PinMappingConfig
    gpio_inputs: Dict[str, GPIOInputNode]
    sht11_sensors: Dict[str, SHT11SensorNode]
    sauna: SaunaRuntimeConfig
    ir: IRRuntimeConfig
    bathroom1: BathroomConfig
    auto_off_devices: AutoOffDevicesConfig
    device_product_types: Dict[str, str] = Field(default_factory=dict)
    blinds: Optional[BlindsConfig] = None
    environmental_schedule: Optional[EnvironmentalScheduleConfig] = None
    weather: WeatherConfig
    boot_seed: Dict[Union[int, str], Any] = {}
    native_rfx: List[NativeRFXConfig] = Field(default_factory=list)
    automations: List[AutomationRuleConfig] = Field(default_factory=list)


def load_config(config_path: str = "config.yaml") -> AppConfig:
    BASE_DIR = Path(__file__).resolve().parent.parent
    env_path = BASE_DIR / ".env"
    runtime_yaml_path = Path(config_path) if Path(config_path).is_absolute() else BASE_DIR / config_path
    hardware_yaml_path = BASE_DIR / "config_hardware.yaml"
    lab_yaml_path = BASE_DIR / "config_lab.yaml"
    hue_yaml_path = BASE_DIR / "config_hue.yaml"  # PC-owned maps / bridge
    zwave_yaml_path = BASE_DIR / "config_zwave.auto.yaml"  # ⚡ UI/system-owned Z-Wave profile
    shelly_yaml_path = BASE_DIR / "config_shelly.auto.yaml"  # UI-owned Shelly include map (G27)
    homewizard_yaml_path = BASE_DIR / "config_homewizard.auto.yaml"  # UI-owned HomeWizard include map (G17)
    automations_yaml_path = BASE_DIR / "automations.auto.yaml"  # ⚡ UI/system-owned hide / auto-off / rules

    # STRICT CHECK 1: Ensure .env file physically exists
    if not env_path.exists():
        raise FileNotFoundError(f"Environment configuration file not found: {env_path}")
    load_dotenv(dotenv_path=env_path)

    if not runtime_yaml_path.exists():
        raise FileNotFoundError(f"Runtime configuration file not found: {runtime_yaml_path}")
    if not hardware_yaml_path.exists():
        raise FileNotFoundError(f"Hardware mapping file not found: {hardware_yaml_path}")

    # 1. Read Runtime Config
    with open(runtime_yaml_path, "r", encoding="utf-8") as file:
        runtime_data = yaml.safe_load(file)

    # 2. Read Static Hardware Config
    with open(hardware_yaml_path, "r", encoding="utf-8") as file:
        hardware_data = yaml.safe_load(file)

    # 3. Read segregated Hue profile (maps on PC; presets merged from .auto below)
    hue_data: Optional[Dict[str, Any]] = None
    if hue_yaml_path.exists():
        with open(hue_yaml_path, "r", encoding="utf-8") as file:
            hue_file_raw = yaml.safe_load(file)
            if isinstance(hue_file_raw, dict):
                hue_data = hue_file_raw.get("hue", hue_file_raw)
                if hue_data:
                    for map_key in ["device_map", "group_map", "scene_map"]:
                        if hue_data.get(map_key) is None:
                            hue_data[map_key] = {}

    # 3a. Pi-owned hue.presets — raw YAML for Pydantic (one of xy/rgb per preset)
    presets_data: Dict[str, Any] = {}
    hue_presets_auto_path = BASE_DIR / "config_hue_presets.auto.yaml"
    if hue_presets_auto_path.exists():
        with open(hue_presets_auto_path, "r", encoding="utf-8") as file:
            presets_file_raw = yaml.safe_load(file)
            if isinstance(presets_file_raw, dict):
                presets_hue = presets_file_raw.get("hue", presets_file_raw)
                if isinstance(presets_hue, dict) and isinstance(presets_hue.get("presets"), dict):
                    presets_data = presets_hue["presets"]
    elif isinstance(hue_data, dict) and isinstance(hue_data.get("presets"), dict):
        presets_data = hue_data["presets"]

    if hue_data is not None:
        hue_data["presets"] = presets_data
    elif presets_data:
        hue_data = {"presets": presets_data}

    # 3b. Read Segregated Z-Wave Config Profile if available
    zwave_data: Optional[Dict[str, Any]] = None
    if zwave_yaml_path.exists():
        with open(zwave_yaml_path, "r", encoding="utf-8") as file:
            zwave_file_raw = yaml.safe_load(file)
            if isinstance(zwave_file_raw, dict):
                zwave_data = zwave_file_raw.get("zwave", zwave_file_raw)

    # 3b2. UI-owned Shelly include map. Missing file = empty map (bridge still starts).
    shelly_data: Dict[str, Any] = {"poll_secs": 60.0, "devices": {}}
    if shelly_yaml_path.exists():
        with open(shelly_yaml_path, "r", encoding="utf-8") as file:
            shelly_file_raw = yaml.safe_load(file)
            if isinstance(shelly_file_raw, dict):
                loaded = shelly_file_raw.get("shelly", shelly_file_raw)
                if isinstance(loaded, dict):
                    shelly_data = loaded

    # 3b3. UI-owned HomeWizard include map (G17). Migrate legacy config.yaml device_map once.
    hw_runtime = runtime_data.get("homewizard") if isinstance(runtime_data.get("homewizard"), dict) else {}
    homewizard_data: Dict[str, Any] = {
        "poll_secs": float(hw_runtime.get("poll_secs") or 60.0),
        "token_file": hw_runtime.get("token_file"),
        "devices": {},
        "device_map": {},
    }
    if homewizard_yaml_path.exists():
        with open(homewizard_yaml_path, "r", encoding="utf-8") as file:
            hw_file_raw = yaml.safe_load(file)
            if isinstance(hw_file_raw, dict):
                loaded_hw = hw_file_raw.get("homewizard", hw_file_raw)
                if isinstance(loaded_hw, dict):
                    homewizard_data["devices"] = loaded_hw.get("devices") or {}
                    if loaded_hw.get("poll_secs") is not None:
                        homewizard_data["poll_secs"] = float(loaded_hw.get("poll_secs") or 60.0)
                    if loaded_hw.get("token_file"):
                        homewizard_data["token_file"] = loaded_hw.get("token_file")
    try:
        from integrations.homewizard_map import maybe_migrate_legacy_device_map

        homewizard_data = maybe_migrate_legacy_device_map(
            runtime_yaml_path,
            homewizard_yaml_path,
            hw_runtime,
            homewizard_data,
        )
    except Exception:
        import logging

        logging.getLogger("wanos.config").warning(
            "G17: HomeWizard device_map migrate failed; continuing with auto file",
            exc_info=True,
        )

    # 3c. Read automatic automations / auto-off / soft-hide / events profile
    auto_data: Dict[str, Any] = {}
    if automations_yaml_path.exists():
        with open(automations_yaml_path, "r", encoding="utf-8") as file:
            auto_raw = yaml.safe_load(file)
            if isinstance(auto_raw, dict):
                auto_data = auto_raw

    # B10B Y1: merge fixed system event seeds into automations.auto.yaml once per
    # load_config that sees the file. Idempotent (keeps show_on_dashboard; forces
    # name/origin/confirm/enabled from constants). Not called from dashboard extract
    # so hot paths that only rebuild RAM do not rewrite YAML. FileNotFound → skip.
    try:
        from core.events_store import merge_system_seeds_into_yaml

        if automations_yaml_path.exists():
            merge_system_seeds_into_yaml()
    except FileNotFoundError:
        pass
    except Exception:
        # Non-fatal: engine can still boot; Admin/events API will surface write errors later.
        import logging

        logging.getLogger("wanos.config").warning(
            "B10B: merge_system_seeds_into_yaml failed; continuing with on-disk events",
            exc_info=True,
        )

    deviceexplorer_hide = auto_data.get(
        "deviceexplorer_hide", runtime_data.get("deviceexplorer_hide", [])
    )
    # auto_off_devices only (no dual-read of legacy lighting:)
    auto_off_data = auto_data.get(
        "auto_off_devices", runtime_data.get("auto_off_devices", {})
    )
    device_product_types = auto_data.get("device_product_types") or {}
    from core.switch_readonly_policy import sanitize_switch_readonly_map

    device_switch_readonly = sanitize_switch_readonly_map(
        auto_data.get("device_switch_readonly") or {}
    )
    automations_data = auto_data.get("automations", runtime_data.get("automations", []))

    # X1 expansion (Y1 branched -> flat engine rules)
    automations_expanded_for_engine = _expand_branched_automations_for_engine(automations_data)

    # 4. Consolidate payloads for unified validation assembly
    compiled_data = {
        "version": runtime_data.get("version", "1.0"),  # ⚡ Pull semantic baseline from absolute file root
        "wanos": runtime_data["wanos"],
        "rfxcom": runtime_data.get("rfxcom"),  # Load native RFX USB settings
        "hue": hue_data,  # ⚡ Injecting modular Hue configuration profile mapping to eliminate KeyErrors
        "epson": runtime_data.get("epson"),
        "lg": runtime_data.get("lg"),
        "pc_wol": runtime_data.get("pc_wol"),
        "homewizard": homewizard_data,  # G17 include map (+ poll_secs / token_file)
        "waterlink": runtime_data.get("waterlink"),
        "sonos": runtime_data.get("sonos"),
        "onkyo": runtime_data.get("onkyo"),
        "zwave": zwave_data,  # ⚡ Injecting modular Z-Wave configuration profile
        "shelly": shelly_data,  # G27 include map (empty when the auto file is absent)
        "deviceexplorer_hide": deviceexplorer_hide,  # ⚡ From automations.auto.yaml
        "device_switch_readonly": device_switch_readonly,  # D3 outbound command ban
        "hardware_links": runtime_data.get("hardware_links"),
        "history": runtime_data.get("history") or {},
        "auth": {
            "shared_pin": os.getenv("AUTH_PIN", "0000"),
            "admin_pin": os.getenv("ADMIN_PIN", "0000"),
            "user_pin": os.getenv("USER_PIN", "1111"),
            "secret_key": os.getenv("SECRET_KEY", "wanos_fallback_insecure_key_change_in_prod"),
            "cookie_expiry_days": runtime_data.get("auth", {}).get("cookie_expiry_days", 30),
            "ban_timeout_mins": runtime_data.get("auth", {}).get("ban_timeout_mins", 30),
            "user_token": runtime_data.get("auth", {}).get("user_token", "default_user_token"),
            "kiosk_token": runtime_data.get("auth", {}).get("kiosk_token", "default_kiosk_token")
        },
        "pins": {
            "safety_gpio": hardware_data["gpio_output"]["safety_gpio"],
            "ir_relais": hardware_data["gpio_output"]["ir_relais"],
            "sauna_relais_phase_U": hardware_data["gpio_output"]["sauna_relais_phase_U"],
            "sauna_relais_phase_V": hardware_data["gpio_output"]["sauna_relais_phase_V"],
            "sauna_relais_phase_W": hardware_data["gpio_output"]["sauna_relais_phase_W"]
        },
        "gpio_inputs": hardware_data.get("gpio_input", {}),
        "sht11_sensors": hardware_data.get("sht11_sensors", {}),
        "sauna": runtime_data["sauna"],
        "ir": runtime_data["ir"],
        "bathroom1": runtime_data["bathroom1"],
        "auto_off_devices": auto_off_data or {},
        "device_product_types": device_product_types if isinstance(device_product_types, dict) else {},
        "blinds": runtime_data.get("blinds"),
        "environmental_schedule": runtime_data.get("environmental_schedule"),
        "weather": runtime_data["weather"],
        "native_rfx": runtime_data.get("native_rfx", []),
        "automations": automations_expanded_for_engine,
    }

    # STRICT CHECK 2: Extract & validate required secret keys
    wanos_pass = os.getenv("WANOS_MQTT_PASSWORD")
    compiled_data["weather"]["api_key"] = os.getenv("OWM_API_KEY")

    if not wanos_pass:
        raise ValueError("CRITICAL: Missing required environment variable 'WANOS_MQTT_PASSWORD' in .env")

    # 4. Inject verified secrets into the nested MQTT objects
    compiled_data["wanos"]["mqtt"]["password"] = wanos_pass

    # ⚡ Safe Credential Fallback Strategy: Populate key from environment using safe .get() to prevent KeyErrors
    if compiled_data.get("hue") is not None and isinstance(compiled_data["hue"], dict):
        if not compiled_data["hue"].get("application_key"):
            compiled_data["hue"]["application_key"] = os.getenv("HUE_API_KEY")

    # 6. Extract Lab Seeding if present
    if lab_yaml_path.exists():
        with open(lab_yaml_path, "r", encoding="utf-8") as lab_file:
            lab_data_raw = yaml.safe_load(lab_file)
            if isinstance(lab_data_raw, dict) and "boot_seed" in lab_data_raw:
                compiled_data["boot_seed"] = lab_data_raw["boot_seed"]

    return AppConfig(**compiled_data)