"""用例导出：Excel 与 Markdown。"""
import re
from io import BytesIO

# Excel/XML 不允许的控制字符（U+0000-U+0008、U+000B-U+000C、U+000E-U+001F）
_ILLEGAL_XML_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def _clean_cell(value) -> str:
    """清洗单元格内容中的非法控制字符，避免 openpyxl 报错。"""
    if not isinstance(value, str):
        return value
    return _ILLEGAL_XML_CHARS.sub("", value).replace("\u0000", "")


def export_excel(requirement, cases) -> BytesIO:
    """生成 Excel 二进制流（openpyxl）。"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from app.models import Category

    wb = Workbook()
    ws = wb.active
    ws.title = "测试用例"

    headers = ["分类", "优先级", "用例标题", "前置条件", "执行步骤", "预期结果", "来源"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="DDEEFF", end_color="DDEEFF", fill_type="solid")

    for case in cases:
        ws.append([
            Category.LABELS.get(case.category, case.category),
            case.priority,
            _clean_cell(case.title),
            _clean_cell(case.preconditions),
            _clean_cell(case.steps),
            _clean_cell(case.expected_result),
            _clean_cell(case.source),
        ])

    # 列宽
    widths = [12, 8, 30, 28, 40, 40, 12]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w

    # 需求信息页
    info = wb.create_sheet("需求信息")
    info.append(["需求标题", _clean_cell(requirement.title)])
    info.append(["需求描述", _clean_cell(requirement.description)])
    info.append(["生成时间", requirement.updated_at.strftime("%Y-%m-%d %H:%M:%S")])

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def export_markdown(requirement, cases) -> str:
    """生成 Markdown 文本。"""
    from app.models import Category

    lines = [
        f"# {requirement.title} - 测试用例",
        "",
        f"> 需求描述：{requirement.description}",
        "",
        f"生成时间：{requirement.updated_at.strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ]

    grouped = {}
    for case in cases:
        grouped.setdefault(case.category, []).append(case)

    for cat in Category.ALL:
        group = grouped.get(cat, [])
        if not group:
            continue
        lines.append(f"## {Category.LABELS[cat]}（{len(group)}）")
        lines.append("")
        for i, case in enumerate(group, 1):
            lines.append(f"### {i}. {case.title}")
            lines.append("")
            lines.append(f"- 优先级：{case.priority}")
            lines.append("- 前置条件：")
            lines.append("")
            for line in case.preconditions.splitlines():
                lines.append(f"  {line}")
            lines.append("")
            lines.append("- 执行步骤：")
            lines.append("")
            for line in case.steps.splitlines():
                lines.append(f"  {line}")
            lines.append("")
            lines.append("- 预期结果：")
            lines.append("")
            for line in case.expected_result.splitlines():
                lines.append(f"  {line}")
            lines.append("")

    return "\n".join(lines)
