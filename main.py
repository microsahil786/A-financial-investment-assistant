"""Entry point for the CO7095 Financial Investment Assistant application."""

from __future__ import annotations

import sys

from investment_assistant.cli import create_sample_state, process_cli_command, run_interactive_cli


def run_demo() -> None:
    """Run a non-interactive end-to-end backend demonstration."""
    state = create_sample_state()
    save_res = process_cli_command(state, "SAVE", {"file_path": "data/demo_state.json"})
    report = process_cli_command(
        state,
        "REPORT",
        {
            "investor_id": "INV-001",
            "portfolio_id": "PORT-001",
            "output_path": "data/demo_report.txt",
        },
    )["report"]
    print(report)
    print(f"\n[Saved state: {save_res['saved']['file_path']} ({save_res['saved']['bytes_written']} bytes)]")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        run_demo()
    else:
        run_interactive_cli()
