import io
from datetime import datetime

from src.models import Policy


STATUS_COLORS = {
    "Overdue": "e74c3c",
    "Expiring Soon": "f39c12",
    "Current": "2ecc71",
    "Under Review": "3498db",
    "Draft": "95a5a6",
    "Expired": "c0392b",
    "Archived": "bdc3c7",
}


def export_excel(policies: list[Policy]) -> bytes:
    try:
        import openpyxl
        from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    except ImportError:
        return b""

    wb = openpyxl.Workbook()

    # --- Policy Register ---
    ws = wb.active
    ws.title = "Policy Register"

    header_fill = PatternFill("solid", fgColor="1F3864")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    thin = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )

    headers = [
        "Policy ID", "Title", "Category", "Owner", "Version",
        "Effective Date", "Next Review", "Status", "Compliance Status",
        "Days Until Review", "Regulatory Ref",
    ]
    col_widths = [14, 35, 18, 20, 10, 14, 14, 14, 16, 16, 20]

    for col, (h, w) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
        ws.column_dimensions[cell.column_letter].width = w

    for row_idx, p in enumerate(policies, 2):
        d = p.to_dict()
        comp_status = d["compliance_status"]
        fill_color = STATUS_COLORS.get(comp_status, "ffffff")
        row_fill = PatternFill("solid", fgColor=fill_color + "40")  # semi-transparent

        values = [
            d["policy_id"], d["title"], d["category"], d["owner"], d["version"],
            d["effective_date"], d["next_review_date"], d["status"], comp_status,
            d["days_until_review"], d["regulatory_ref"],
        ]
        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col, value=val)
            cell.border = thin
            if col == 9:  # compliance status column — strong color
                cell.fill = PatternFill("solid", fgColor=fill_color)
                if fill_color in ("e74c3c", "c0392b"):
                    cell.font = Font(color="FFFFFF", bold=True)
            else:
                cell.fill = row_fill

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    # --- Summary sheet ---
    ws2 = wb.create_sheet("Summary")
    ws2.column_dimensions["A"].width = 25
    ws2.column_dimensions["B"].width = 15

    from src.analytics import summary_stats, by_category, by_status
    stats = summary_stats(policies)
    cat_counts = by_category(policies)
    status_counts = by_status(policies)

    ws2["A1"] = "Compliance Policy Summary"
    ws2["A1"].fill = header_fill
    ws2["A1"].font = Font(color="FFFFFF", bold=True, size=13)
    ws2.merge_cells("A1:B1")
    ws2["A1"].alignment = Alignment(horizontal="center")

    summary_data = [
        ("Generated", datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("Total Policies", stats["total"]),
        ("Active", stats["active"]),
        ("Overdue", stats["overdue"]),
        ("Expiring Soon (30d)", stats["expiring_soon"]),
        ("Currently Compliant", stats["current"]),
        ("", ""),
        ("By Category", ""),
    ]
    for cat, cnt in cat_counts.items():
        summary_data.append((cat, cnt))
    summary_data.append(("", ""))
    summary_data.append(("By Compliance Status", ""))
    for st, cnt in status_counts.items():
        summary_data.append((st, cnt))

    for r_idx, (key, val) in enumerate(summary_data, 2):
        ws2.cell(row=r_idx, column=1, value=key).font = Font(bold=bool(key and val == ""))
        ws2.cell(row=r_idx, column=2, value=val)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
