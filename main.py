"""Faza 0 CLI girişi: prompt → pipeline → nəticə.

İstifadə:
    python main.py --channel kids_tales --prompt "Balaca tülkü itmiş ulduzunu axtarır"
"""
from __future__ import annotations

import argparse
import json

from core.state import new_state
from graph import build_graph


def main() -> None:
    parser = argparse.ArgumentParser(description="Video Generator Agent (Faza 0)")
    parser.add_argument("--channel", required=True, help="kanal id (channels/<id>/bible.json)")
    parser.add_argument("--prompt", required=True, help="hekayə prompt-u")
    args = parser.parse_args()

    app = build_graph()
    state = new_state(prompt=args.prompt, channel_id=args.channel)
    result = app.invoke(state)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result.get("errors"):
        print("\nXƏBƏRDARLIQLAR:")
        for e in result["errors"]:
            print(f"  - {e}")


if __name__ == "__main__":
    main()
