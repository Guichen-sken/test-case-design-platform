from app.models import TestCase


def build_cases_from_requirement(requirement):
    summary = requirement.description.strip().replace("\r", "")
    short_text = summary.split("\n")[0][:80] if summary else requirement.title

    return [
        TestCase(
            title=f"{requirement.title} - 主流程验证",
            preconditions="系统可正常访问，用户已进入目标功能页面。",
            steps=f"1. 打开目标页面。\n2. 按需求执行主流程。\n3. 输入或操作内容：{short_text}",
            expected_result="主流程执行成功，页面反馈与需求描述一致。",
            priority="P1",
        ),
        TestCase(
            title=f"{requirement.title} - 必填与校验验证",
            preconditions="系统处于可录入或可提交状态。",
            steps="1. 保持关键字段为空或输入非法内容。\n2. 触发提交或下一步操作。\n3. 观察校验提示。",
            expected_result="系统给出明确校验提示，不允许非法数据提交。",
            priority="P1",
        ),
        TestCase(
            title=f"{requirement.title} - 异常与边界验证",
            preconditions="系统功能可重复操作。",
            steps="1. 输入边界值、超长文本或重复操作。\n2. 提交并观察系统表现。\n3. 刷新后再次确认数据状态。",
            expected_result="系统处理稳定，不报错，数据状态符合预期。",
            priority="P2",
        ),
    ]
