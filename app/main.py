from __future__ import annotations

from nicegui import ui
from nicegui import run as nicegui_run

try:
    from app.db import init_db
    from app.pages.home import register_pages
except ModuleNotFoundError:
    from db import init_db
    from pages.home import register_pages


def _patch_nicegui_process_pool() -> None:
    original_setup = nicegui_run.setup

    def safe_setup() -> None:
        try:
            original_setup()
        except PermissionError:
            nicegui_run.process_pool = None

    nicegui_run.setup = safe_setup


def main() -> None:
    init_db()
    _patch_nicegui_process_pool()
    register_pages()
    ui.run(
        title="成长系统 v1",
        host="127.0.0.1",
        port=8080,
        reload=False,
        show=False,
    )


if __name__ in {"__main__", "__mp_main__"}:
    main()
