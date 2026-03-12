from __future__ import annotations

from nicegui import ui

try:
    from app.db import add_checkin, get_today_total_points, list_recent_checkins
    from app.models import CheckinCreate, TASK_CATEGORIES
except ModuleNotFoundError:
    from db import add_checkin, get_today_total_points, list_recent_checkins
    from models import CheckinCreate, TASK_CATEGORIES


def register_pages() -> None:
    @ui.page("/")
    def home_page() -> None:
        with ui.column().classes("w-full max-w-4xl mx-auto p-6 gap-6"):
            ui.label("成长系统 v1").classes("text-3xl font-bold")

            with ui.card().classes("w-full"):
                ui.label("新增打卡").classes("text-xl")

                category = ui.select(
                    TASK_CATEGORIES,
                    value=TASK_CATEGORIES[0],
                    label="任务分类",
                ).classes("w-full")
                description = ui.input(
                    label="内容说明",
                    placeholder="例如：背单词 30 分钟",
                ).classes("w-full")
                points = ui.number(
                    label="获得积分",
                    value=10,
                    min=1,
                    step=1,
                    format="%.0f",
                ).classes("w-full")

                def submit_checkin() -> None:
                    try:
                        add_checkin(
                            CheckinCreate(
                                category=category.value or TASK_CATEGORIES[0],
                                description=description.value or "",
                                points=int(points.value or 0),
                            )
                        )
                    except ValueError as exc:
                        ui.notify(str(exc), type="negative")
                        return

                    description.value = ""
                    points.value = 10
                    ui.notify("打卡已保存", type="positive")
                    summary_section.refresh()

                ui.button("保存打卡", on_click=submit_checkin)

            @ui.refreshable
            def summary_section() -> None:
                with ui.column().classes("w-full gap-4"):
                    ui.label(f"今日总积分：{get_today_total_points()}").classes(
                        "text-lg font-medium"
                    )

                    recent_records = list_recent_checkins(limit=10)
                    if not recent_records:
                        ui.label("最近还没有打卡记录")
                        return

                    columns = [
                        {"name": "created_at", "label": "时间", "field": "created_at", "align": "left"},
                        {"name": "category", "label": "分类", "field": "category", "align": "left"},
                        {"name": "description", "label": "内容说明", "field": "description", "align": "left"},
                        {"name": "points", "label": "积分", "field": "points", "align": "right"},
                    ]
                    rows = [
                        {
                            "id": record.id,
                            "created_at": record.created_at,
                            "category": record.category,
                            "description": record.description,
                            "points": record.points,
                        }
                        for record in recent_records
                    ]

                    ui.label("最近 10 条打卡记录").classes("text-lg font-medium")
                    ui.table(columns=columns, rows=rows, row_key="id").classes("w-full")

            summary_section()
