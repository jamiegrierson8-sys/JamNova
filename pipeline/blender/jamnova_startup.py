"""Runs when Blender is started through `bin/jamnova blender`.

Makes every scene in this Blender session MCP-ready:
  * MCP server port follows BLENDER_PORT and auto-start stays on
  * Poly Haven (free, no key) is switched on
  * Meshy / Tripo / Poly Pizza generators are switched on only when their key was
    passed in the environment by the launcher (keys are never written to the .blend)
"""
import os

import bpy
from bpy.app.handlers import persistent

# .env key -> variable the MCP for Blender add-on reads at call time.
_KEY_MAP = {
    "MESHY_API_KEY": "BLENDERMCP_MESHY_API_KEY",
    "TRIPO_API_KEY": "BLENDERMCP_TRIPO_API_KEY",
    "FAL_KEY": "BLENDERMCP_FAL_API_KEY",
    "POLYPIZZA_API_KEY": "BLENDERMCP_POLYPIZZA_API_KEY",
}


def _load_dotenv() -> None:
    """Copy provider keys from $JAMNOVA_HOME/.env into this process only (never logged)."""
    home = os.environ.get("JAMNOVA_HOME") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(home, ".env")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key, value = key.strip(), value.strip().strip('"').strip("'")
            if key in _KEY_MAP and value:
                os.environ.setdefault(_KEY_MAP[key], value)
            elif key == "BLENDER_PORT" and value:
                os.environ.setdefault("BLENDER_PORT", value)


_load_dotenv()

_PROVIDERS = {
    "blendermcp_use_meshy": "BLENDERMCP_MESHY_API_KEY",
    "blendermcp_use_tripo": "BLENDERMCP_TRIPO_API_KEY",
    "blendermcp_use_polypizza": "BLENDERMCP_POLYPIZZA_API_KEY",
}


def _configure_scene(scene) -> None:
    if not hasattr(scene, "blendermcp_port"):
        print("[jamnova] MCP for Blender add-on is not enabled; run scripts/bootstrap.sh")
        return
    try:
        scene.blendermcp_port = int(os.environ.get("BLENDER_PORT", "9876"))
    except ValueError:
        pass
    scene.blendermcp_auto_start_server = True
    if hasattr(scene, "blendermcp_use_polyhaven"):
        scene.blendermcp_use_polyhaven = True
    for prop, env_name in _PROVIDERS.items():
        if hasattr(scene, prop):
            setattr(scene, prop, bool(os.environ.get(env_name)))


def _start_bridge() -> None:
    """Start the add-on's server on the port just set. The add-on starts itself once, on the
    port the scene had when it looked; if that was its default and another Blender holds it
    (always so for a second Blender), it gives up and never looks again."""
    if bpy.app.background or not hasattr(bpy.context.scene, "blendermcp_port"):
        return
    try:
        bpy.ops.blendermcp.start_server()          # does nothing if it is already serving
    except Exception as error:                     # noqa: BLE001 - reported, never fatal to Blender starting
        print(f"[jamnova] could not start the MCP bridge: {error}", flush=True)


def _configure_all():
    for scene in bpy.data.scenes:
        _configure_scene(scene)
    _start_bridge()
    print(f"[jamnova] Blender {bpy.app.version_string} ready; MCP port {os.environ.get('BLENDER_PORT', '9876')}; "
          f"online access: {bpy.app.online_access}", flush=True)
    return None  # run once


@persistent
def _on_load(_unused):
    bpy.app.timers.register(_configure_all, first_interval=0.1)


if _on_load not in bpy.app.handlers.load_post:
    bpy.app.handlers.load_post.append(_on_load)
bpy.app.timers.register(_configure_all, first_interval=0.1)
