import json

from flask import (
    Blueprint,
    Response,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from app import db
from app.models import Category, Field, FieldType, Module, Requirement, Rule, TestCase
from app.services.engine import generate_cases
from app.services.exporters import export_excel, export_markdown


main_bp = Blueprint("main", __name__)


def _load_requirement(requirement_id: int) -> Requirement:
    return Requirement.query.get_or_404(requirement_id)


def _flash_success(message: str):
    flash(message, "success")


# ---------- 页面 ----------

@main_bp.get("/")
def index():
    requirements = Requirement.query.order_by(Requirement.created_at.desc()).all()
    return render_template("index.html", requirements=requirements)


@main_bp.get("/requirements/<int:requirement_id>")
def requirement_detail(requirement_id: int):
    requirement = _load_requirement(requirement_id)
    requirements = Requirement.query.order_by(Requirement.created_at.desc()).all()
    cases = TestCase.query.filter_by(requirement_id=requirement_id).order_by(
        TestCase.created_at.desc()
    ).all()
    first_module = requirement.modules[0] if requirement.modules else None
    return render_template(
        "requirement_detail.html",
        requirements=requirements,
        requirement=requirement,
        categories=Category.ALL,
        category_labels=Category.LABELS,
        field_type_labels=FieldType.LABELS,
        cases=cases,
        module_id=first_module.id if first_module else 0,
    )


# ---------- 需求 ----------

@main_bp.post("/requirements")
def create_requirement():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    if not title or not description:
        flash("需求标题和需求内容都不能为空。", "danger")
        return redirect(url_for("main.index"))

    requirement = Requirement(title=title, description=description, source="手动录入")
    db.session.add(requirement)
    db.session.commit()

    _flash_success("需求已保存，请继续录入功能模块、字段与规则。")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement.id))


# ---------- 功能模块 ----------

@main_bp.post("/requirements/<int:requirement_id>/modules")
def create_module(requirement_id: int):
    requirement = _load_requirement(requirement_id)
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()

    if not name:
        flash("模块名称不能为空。", "danger")
        return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))

    sort_order = len(requirement.modules)
    module = Module(name=name, description=description, sort_order=sort_order)
    requirement.modules.append(module)
    db.session.commit()

    _flash_success(f"已添加模块「{name}」。")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))


# ---------- 字段 ----------

@main_bp.post("/requirements/<int:requirement_id>/fields")
def create_field(requirement_id: int):
    module = Module.query.get_or_404(int(request.form.get("module_id", 0)))
    requirement_id = module.requirement_id

    name = request.form.get("name", "").strip()
    field_type = request.form.get("field_type", FieldType.TEXT).strip()
    required = request.form.get("required") == "on"
    min_value = request.form.get("min_value", "").strip()
    max_value = request.form.get("max_value", "").strip()
    enum_values = request.form.get("enum_values", "").strip()
    description = request.form.get("description", "").strip()

    if not name:
        flash("字段名称不能为空。", "danger")
        return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))

    enum_json = None
    if field_type == FieldType.ENUM:
        options = [o.strip() for o in enum_values.replace("\n", ",").split(",") if o.strip()]
        if not options:
            flash("枚举字段必须填写至少一个选项。", "danger")
            return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))
        enum_json = json.dumps(options, ensure_ascii=False)

    field = Field(
        module=module,
        name=name,
        field_type=field_type,
        required=required,
        min_value=float(min_value) if min_value else None,
        max_value=float(max_value) if max_value else None,
        enum_values=enum_json,
        description=description,
        sort_order=len(module.fields),
    )
    db.session.add(field)
    db.session.commit()

    _flash_success(f"已添加字段「{name}」。")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))


# ---------- 业务规则 ----------

@main_bp.post("/requirements/<int:requirement_id>/rules")
def create_rule(requirement_id: int):
    requirement = _load_requirement(requirement_id)
    content = request.form.get("content", "").strip()

    if not content:
        flash("业务规则内容不能为空。", "danger")
        return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))

    rule = Rule(requirement=requirement, content=content)
    db.session.add(rule)
    db.session.commit()

    _flash_success("已添加业务规则。")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))


# ---------- 用例生成与保存 ----------

@main_bp.post("/requirements/<int:requirement_id>/generate-cases")
def generate_cases_route(requirement_id: int):
    requirement = _load_requirement(requirement_id)

    generated = generate_cases(requirement)
    for case in generated:
        model = case.to_model(requirement_id=requirement_id, source="规则引擎")
        db.session.add(model)
    db.session.commit()

    _flash_success(f"已生成 {len(generated)} 条测试用例。")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))


@main_bp.post("/requirements/<int:requirement_id>/cases")
def create_case(requirement_id: int):
    requirement = _load_requirement(requirement_id)

    title = request.form.get("case_title", "").strip()
    category = request.form.get("category", Category.POSITIVE).strip()
    preconditions = request.form.get("preconditions", "").strip()
    steps = request.form.get("steps", "").strip()
    expected_result = request.form.get("expected_result", "").strip()
    priority = request.form.get("priority", "P2").strip() or "P2"

    if not all([title, preconditions, steps, expected_result]):
        flash("测试用例信息不完整，请补全后再保存。", "danger")
        return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))

    test_case = TestCase(
        requirement=requirement,
        category=category,
        title=title,
        preconditions=preconditions,
        steps=steps,
        expected_result=expected_result,
        priority=priority,
        source="手动创建",
    )
    db.session.add(test_case)
    db.session.commit()

    _flash_success("测试用例已保存。")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))


# ---------- 导出 ----------

@main_bp.get("/requirements/<int:requirement_id>/export/excel")
def export_excel_route(requirement_id: int):
    requirement = _load_requirement(requirement_id)
    cases = TestCase.query.filter_by(requirement_id=requirement_id).all()
    buf = export_excel(requirement, cases)

    filename = f"test-cases-{requirement.id}.xlsx"
    return Response(
        buf.getvalue(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@main_bp.get("/requirements/<int:requirement_id>/export/markdown")
def export_markdown_route(requirement_id: int):
    requirement = _load_requirement(requirement_id)
    cases = TestCase.query.filter_by(requirement_id=requirement_id).all()
    text = export_markdown(requirement, cases)

    filename = f"test-cases-{requirement.id}.md"
    return Response(
        text,
        mimetype="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ---------- 删除 ----------

@main_bp.post("/requirements/<int:requirement_id>/delete")
def delete_requirement(requirement_id: int):
    requirement = _load_requirement(requirement_id)
    db.session.delete(requirement)
    db.session.commit()
    _flash_success("需求及其用例已删除。")
    return redirect(url_for("main.index"))


@main_bp.post("/cases/<int:case_id>/delete")
def delete_case(case_id: int):
    case = TestCase.query.get_or_404(case_id)
    requirement_id = case.requirement_id
    db.session.delete(case)
    db.session.commit()
    _flash_success("用例已删除。")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement_id))
