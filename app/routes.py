from flask import Blueprint, flash, redirect, render_template, request, url_for

from app import db
from app.models import Requirement, TestCase
from app.services.case_generator import build_cases_from_requirement


main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    requirements = Requirement.query.order_by(Requirement.created_at.desc()).all()
    latest_requirement = requirements[0] if requirements else None
    return render_template(
        "index.html",
        requirements=requirements,
        selected_requirement=latest_requirement,
    )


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

    flash("需求已保存。", "success")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement.id))


@main_bp.get("/requirements/<int:requirement_id>")
def requirement_detail(requirement_id: int):
    requirement = Requirement.query.get_or_404(requirement_id)
    requirements = Requirement.query.order_by(Requirement.created_at.desc()).all()
    return render_template(
        "index.html",
        requirements=requirements,
        selected_requirement=requirement,
    )


@main_bp.post("/requirements/<int:requirement_id>/generate-cases")
def generate_cases(requirement_id: int):
    requirement = Requirement.query.get_or_404(requirement_id)

    generated_cases = build_cases_from_requirement(requirement)
    for case in generated_cases:
        case.requirement = requirement
        case.source = "系统生成"
        db.session.add(case)

    db.session.commit()
    flash("测试用例已生成并保存到本地数据库。", "success")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement.id))


@main_bp.post("/requirements/<int:requirement_id>/cases")
def create_case(requirement_id: int):
    requirement = Requirement.query.get_or_404(requirement_id)

    title = request.form.get("case_title", "").strip()
    preconditions = request.form.get("preconditions", "").strip()
    steps = request.form.get("steps", "").strip()
    expected_result = request.form.get("expected_result", "").strip()
    priority = request.form.get("priority", "P2").strip() or "P2"

    if not all([title, preconditions, steps, expected_result]):
        flash("测试用例信息不完整，请补全后再保存。", "danger")
        return redirect(url_for("main.requirement_detail", requirement_id=requirement.id))

    test_case = TestCase(
        requirement=requirement,
        title=title,
        preconditions=preconditions,
        steps=steps,
        expected_result=expected_result,
        priority=priority,
        source="手动创建",
    )
    db.session.add(test_case)
    db.session.commit()

    flash("测试用例已保存。", "success")
    return redirect(url_for("main.requirement_detail", requirement_id=requirement.id))
