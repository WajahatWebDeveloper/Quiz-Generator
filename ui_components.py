def render_activity_feed_card(
    title: str,
    items: list[dict] | None = None,
    empty_text: str = "No recent activity yet.",
    max_items: int = 5,
    height_px: int | None = None,
    default_icon: str = "",
) -> None:
    palette = [
        ("#F3E5BE", "#7A5812"),
        ("#E5E7EB", "#4B5563"),
        ("#CFECE4", "#1F6F5C"),
        ("#E3EBD3", "#4F692A"),
        ("#F6DDD2", "#8C4A2E"),
    ]

    safe_max = max(1, int(max_items or 5))
    visible_items = list(items or [])[:safe_max]

    if not visible_items:
        rows_html = f'<div style="padding:18px 0;font-size:13px;color:#8E8CA6;">{empty_text}</div>'
        computed_h = int(height_px) if height_px is not None else 170
    else:
        rendered_rows = []
        estimated_total_h = 84

        for idx, item in enumerate(visible_items):
            actor = str((item or {}).get("actor", "Item"))
            action = str((item or {}).get("action", ""))
            custom_sub = str((item or {}).get("subtext", "")).strip()
            stamp = custom_sub if custom_sub else _format_relative_stamp(str((item or {}).get("timestamp", "")))
            icon_cls = str((item or {}).get("icon") or default_icon or "").strip()
            bg_col, fg_col = palette[idx % len(palette)]
            border_css = "border-bottom:1px solid #F1EFF9;" if idx < len(visible_items) - 1 else ""

            if icon_cls:
                badge_inner = f'<i class="{icon_cls}" style="font-size:14px;color:{fg_col};"></i>'
            else:
                badge_inner = _initials_badge_text(actor)

            combined_len = len(actor) + len(action) + len(stamp)
            row_h = 72 + (max(0, (combined_len - 85) // 75) * 20)
            estimated_total_h += row_h

            rendered_rows.append(
                f"""
                <div style="display:flex;align-items:flex-start;gap:14px;padding:13px 0;width:100%;box-sizing:border-box;{border_css}">
                    <div style="
                        width:36px;
                        height:36px;
                        border-radius:50%;
                        background:{bg_col};
                        color:{fg_col};
                        font-size:12px;
                        font-weight:700;
                        display:flex;
                        align-items:center;
                        justify-content:center;
                        flex-shrink:0;
                        margin-top:2px;
                        letter-spacing:0.02em;
                    ">{badge_inner}</div>
                    <div style="min-width:0;flex:1;">
                        <div style="font-size:13.5px;line-height:1.45;color:#121127;word-break:break-word;overflow-wrap:anywhere;">
                            <span style="font-weight:700;color:#121127;">{actor}</span>
                            <span style="font-weight:400;color:#4B4963;"> {action}</span>
                        </div>
                        <div style="font-size:12px;color:#8E8CA6;margin-top:4px;line-height:1.35;word-break:break-word;">{stamp}</div>
                    </div>
                </div>
                """
            )
        rows_html = "".join(rendered_rows)
        if height_px is not None:
            computed_h = int(height_px)
        else:
            computed_h = max(240, estimated_total_h + 36)

    html_block = f"""
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" crossorigin="anonymous" referrerpolicy="no-referrer" />
    <div style="
        background:#FFFFFF;
        border:1px solid #E6E4F2;
        border-radius:20px;
        padding:20px 22px 16px 22px;
        box-shadow:0 8px 24px rgba(18,17,39,0.04);
        font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
        width:100%;
        box-sizing:border-box;
        margin-bottom:8px;
    ">
        <div style="font-size:16px;font-weight:700;color:#121127;margin-bottom:8px;line-height:1.3;">{title}</div>
        {rows_html}
    </div>
    """

    components.html(_compact_html(html_block), height=computed_h)
