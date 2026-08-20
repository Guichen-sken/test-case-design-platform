"""五类用例生成策略：正向 / 反向 / 发散 / 边界 / 异常。

设计目标：
- 正向：覆盖需求主流程、关键字段正常输入。
- 反向：违反字段规则、业务规则、格式约束的输入。
- 发散：不同取值组合、分支路径、变体场景。
- 边界：临界值、极值、边界条件。
- 异常：用户的离谱操作（特殊字符注入、超长、重复提交、并发、极端顺序等）。
"""
from typing import List

from app.models import Category, FieldType
from app.services.engine.base import (
    BaseStrategy,
    GeneratedCase,
    GenerationContext,
    SPECIAL_CHARS,
    ULTRA_LONG_TEXT,
    EMOJI_TEXT,
    MIXED_CASE_TEXT,
    boundary_values,
)


class PositiveStrategy(BaseStrategy):
    category = Category.POSITIVE

    def generate(self) -> List[GeneratedCase]:
        cases = []
        req = self.ctx.requirement

        # 1) 主流程
        cases.append(self._make(
            title=f"{req.title} - 主流程成功执行",
            steps=[
                "打开目标功能页面",
                f"按需求描述执行主流程：{req.title}",
                "提交/完成关键操作",
            ],
            expected="主流程执行成功，结果与需求描述一致，无报错。",
            priority="P1",
        ))

        # 2) 每个模块的正向核心操作
        for module in self.ctx.modules:
            cases.append(self._make(
                title=f"{module.name} - 正常执行",
                steps=[
                    f"进入「{module.name}」模块",
                    "按正常业务流程完成核心操作",
                    "确认页面反馈与数据落库结果",
                ],
                expected=f"「{module.name}」功能正常，数据保存正确，反馈符合预期。",
                priority="P1",
            ))

        # 3) 每个必填字段的合法输入
        for field in self.ctx.fields:
            if not field.required:
                continue
            valid = self._valid_sample(field)
            cases.append(self._make(
                title=f"{self._field_label(field)} 合法输入通过",
                steps=[
                    f"在「{field.name}」输入合法值：{valid}",
                    "其余字段填写合规数据",
                    "提交并观察结果",
                ],
                expected=f"输入被接受，校验通过，流程继续。",
                priority="P1",
            ))

        return cases

    def _valid_sample(self, field) -> str:
        t = field.field_type
        if t == FieldType.ENUM and field.enum_options:
            return field.enum_options[0]
        if t == FieldType.BOOLEAN:
            return "true"
        if t == FieldType.EMAIL:
            return "user@example.com"
        if t == FieldType.PHONE:
            return "13800138000"
        if t in (FieldType.NUMBER, FieldType.INTEGER, FieldType.DECIMAL):
            if field.min_value is not None and field.max_value is not None:
                return str((field.min_value + field.max_value) / 2)
            return "10"
        if t == FieldType.PASSWORD:
            return "P@ssw0rd123"
        if t == FieldType.DATE:
            return "2026-01-15"
        if t == FieldType.DATETIME:
            return "2026-01-15 10:30:00"
        return "正常输入值"


class ReverseStrategy(BaseStrategy):
    category = Category.REVERSE

    def generate(self) -> List[GeneratedCase]:
        cases = []
        req = self.ctx.requirement

        # 1) 需求级反向：业务规则不满足
        for rule in self.ctx.rules:
            cases.append(self._make(
                title=f"业务规则 - 违反规则「{rule.content[:40]}」",
                steps=[
                    "进入目标功能页面",
                    f"构造违反业务规则的输入：{rule.content}",
                    "提交操作",
                ],
                expected="系统拒绝该操作并给出明确提示，不产生非法数据。",
                priority="P1",
            ))

        # 2) 字段级反向：必填、格式、范围
        for field in self.ctx.fields:
            t = field.field_type
            if field.required:
                cases.append(self._make(
                    title=f"{self._field_label(field)} 必填校验 - 留空提交",
                    steps=[
                        f"保持「{field.name}」为空",
                        "其他字段填写正确",
                        "提交",
                    ],
                    expected="系统提示该字段必填，禁止提交。",
                    priority="P1",
                ))
            # 格式错误
            if t == FieldType.EMAIL:
                cases.append(self._make(
                    title=f"{self._field_label(field)} 格式校验 - 非法邮箱",
                    steps=[f"在「{field.name}」输入：not-an-email", "提交"],
                    expected="系统提示邮箱格式错误。",
                ))
            elif t == FieldType.PHONE:
                cases.append(self._make(
                    title=f"{self._field_label(field)} 格式校验 - 非法手机号",
                    steps=[f"在「{field.name}」输入：12345", "提交"],
                    expected="系统提示手机号格式错误。",
                ))
            elif t in (FieldType.INTEGER, FieldType.NUMBER, FieldType.DECIMAL):
                cases.append(self._make(
                    title=f"{self._field_label(field)} 类型校验 - 输入非数字",
                    steps=[f"在「{field.name}」输入：abc", "提交"],
                    expected="系统提示只能输入数字。",
                ))
            # 枚举外值
            if t == FieldType.ENUM and field.enum_options:
                cases.append(self._make(
                    title=f"{self._field_label(field)} 枚举校验 - 输入未定义选项",
                    steps=[f"在「{field.name}」输入枚举外的值：OTHER_UNKNOWN", "提交"],
                    expected="系统拒绝未定义的枚举值。",
                ))

        # 3) 数值/长度越界（反向）
        for field in self.ctx.fields:
            t = field.field_type
            if t in (FieldType.NUMBER, FieldType.INTEGER, FieldType.DECIMAL):
                lo, hi = field.min_value, field.max_value
                if lo is not None:
                    cases.append(self._make(
                        title=f"{self._field_label(field)} 下限校验 - 小于最小值",
                        steps=[f"在「{field.name}」输入：{lo - 1 if t == FieldType.INTEGER else lo - 0.01}", "提交"],
                        expected="系统提示数值不能小于最小值。",
                    ))
                if hi is not None:
                    cases.append(self._make(
                        title=f"{self._field_label(field)} 上限校验 - 大于最大值",
                        steps=[f"在「{field.name}」输入：{hi + 1 if t == FieldType.INTEGER else hi + 0.01}", "提交"],
                        expected="系统提示数值不能大于最大值。",
                    ))

        return cases


class DivergentStrategy(BaseStrategy):
    category = Category.DIVERGENT

    def generate(self) -> List[GeneratedCase]:
        cases = []
        req = self.ctx.requirement

        # 1) 枚举字段：每个选项各一用例
        for field in self.ctx.fields:
            if field.field_type == FieldType.ENUM and field.enum_options:
                for opt in field.enum_options:
                    cases.append(self._make(
                        title=f"{self._field_label(field)} 枚举取值 - {opt}",
                        steps=[
                            f"在「{field.name}」选择/输入：{opt}",
                            "提交",
                        ],
                        expected=f"系统正确处理枚举值「{opt}」，结果符合预期。",
                    ))

        # 2) 布尔字段：true/false 分支
        for field in self.ctx.fields:
            if field.field_type == FieldType.BOOLEAN:
                for val in ("true", "false"):
                    cases.append(self._make(
                        title=f"{self._field_label(field)} 布尔分支 - {val}",
                        steps=[f"将「{field.name}」设为：{val}", "提交并观察分支行为"],
                        expected=f"系统按 {val} 分支执行，行为符合预期。",
                    ))

        # 3) 多字段组合变体（取前若干字段做两两组合）
        fields = self.ctx.fields
        if len(fields) >= 2:
            combos = [
                (fields[0], fields[1]),
                (fields[-2], fields[-1]) if len(fields) > 2 else None,
            ]
            for combo in combos:
                if not combo:
                    continue
                a, b = combo
                cases.append(self._make(
                    title=f"组合场景 - {a.name}×{b.name}",
                    steps=[
                        f"同时设置「{a.name}」与「{b.name}」为边界附近的不同组合",
                        "提交",
                    ],
                    expected="组合输入被正确处理，无冲突、无遗漏校验。",
                ))

        # 4) 重复操作 / 返回再提交
        cases.append(self._make(
            title=f"{req.title} - 重复提交相同数据",
            steps=[
                "提交一次成功数据",
                "不修改再次提交相同数据",
            ],
            expected="系统幂等处理或给出重复提交提示，不产生脏数据。",
        ))

        return cases


class BoundaryStrategy(BaseStrategy):
    category = Category.BOUNDARY

    def generate(self) -> List[GeneratedCase]:
        cases = []
        for field in self.ctx.fields:
            t = field.field_type
            vals = boundary_values(field)
            if not vals:
                continue
            if t in (FieldType.NUMBER, FieldType.INTEGER, FieldType.DECIMAL):
                for v in vals:
                    cases.append(self._make(
                        title=f"{self._field_label(field)} 边界值 - {v}",
                        steps=[f"在「{field.name}」输入边界值：{v}", "提交"],
                        expected="边界值被正确处理：临界值通过，越界值被拦截。",
                    ))
            elif t in (FieldType.TEXT, FieldType.TEXTAREA, FieldType.PASSWORD, FieldType.EMAIL, FieldType.PHONE):
                for v in vals:
                    tag = "最短" if len(v) <= 2 else "最大长度" if len(v) == int(field.max_value or 0) else "超长"
                    cases.append(self._make(
                        title=f"{self._field_label(field)} 长度边界 - {tag}({len(v)}字符)",
                        steps=[f"在「{field.name}」输入：{v}", "提交"],
                        expected="长度边界被正确处理：临界长度通过，超长被拦截。",
                    ))

        # 日期/时间边界
        for field in self.ctx.fields:
            if field.field_type in (FieldType.DATE, FieldType.DATETIME):
                cases.append(self._make(
                    title=f"{self._field_label(field)} 日期边界 - 极端日期",
                    steps=["输入 0000-00-00 / 9999-12-31 / 2月30日 等极端日期", "提交"],
                    expected="系统校验日期合法性：非法日期被拦截，极端合法日期正确处理。",
                ))

        return cases


class ExceptionStrategy(BaseStrategy):
    """异常场景：用户的离谱操作，而非简单反向。"""
    category = Category.EXCEPTION

    def generate(self) -> List[GeneratedCase]:
        cases = []
        req = self.ctx.requirement

        # 1) 注入类攻击
        payloads = [
            ("SQL 注入", SPECIAL_CHARS[0]),
            ("XSS 脚本", SPECIAL_CHARS[2]),
            ("命令/语句注入", SPECIAL_CHARS[3]),
            ("特殊转义字符", "\\u0000 空字节"),
            ("控制字符", "\x01\x02\x03"),
        ]
        for name, payload in payloads:
            cases.append(self._make(
                title=f"{req.title} - 恶意输入：{name}",
                steps=[f"在输入框粘贴：{payload}", "提交"],
                expected="系统对输入进行安全转义/校验，无注入执行、无页面破坏，数据安全。",
                priority="P1",
            ))

        # 2) 超大数据
        cases.append(self._make(
            title=f"{req.title} - 超长文本轰炸",
            steps=[f"在文本字段粘贴 {len(ULTRA_LONG_TEXT)} 字符的超长内容", "提交"],
            expected="系统限制长度或稳定处理，不崩溃、不卡死、不产生异常数据。",
        ))
        cases.append(self._make(
            title=f"{req.title} - Emoji/全角/混合字符",
            steps=[f"输入：{EMOJI_TEXT[:40]}...", f"再输入全角字符：{MIXED_CASE_TEXT}", "提交"],
            expected="系统正确处理 Unicode 字符，无乱码、无截断异常。",
        ))

        # 3) 操作异常
        cases.append(self._make(
            title=f"{req.title} - 极速双击/连点提交",
            steps=["快速连续点击提交按钮 10+ 次"],
            expected="系统防重复提交，仅产生一条数据或给出明确提示。",
        ))
        cases.append(self._make(
            title=f"{req.title} - 并发操作同一数据",
            steps=["两个窗口同时打开并编辑同一条数据", "先后保存"],
            expected="系统处理并发冲突：乐观锁/版本校验或明确冲突提示，不覆盖丢失。",
            priority="P1",
        ))
        cases.append(self._make(
            title=f"{req.title} - 操作中途中断/刷新",
            steps=["填写到一半直接刷新页面", "或提交瞬间断网", "重新进入"],
            expected="系统状态一致，无半截数据，可重新操作。",
        ))
        cases.append(self._make(
            title=f"{req.title} - 极端操作顺序",
            steps=["先删数据再查看详情", "先改只读状态再提交", "连续撤销/重做"],
            expected="系统在异常顺序下稳定，不抛错、状态正确。",
        ))
        cases.append(self._make(
            title=f"{req.title} - 空数据/空列表处理",
            steps=["在无数据状态下执行查询/导出/统计"],
            expected="系统给出友好空态提示，不报错。",
        ))

        # 4) 字段级离谱输入
        for field in self.ctx.fields:
            t = field.field_type
            if t == FieldType.ENUM:
                cases.append(self._make(
                    title=f"{self._field_label(field)} 异常输入 - 空格/特殊字符枚举",
                    steps=[f"在「{field.name}」输入带空格或特殊字符的枚举值：' {SPECIAL_CHARS[1]} '", "提交"],
                    expected="系统正确校验，不产生意外数据。",
                ))
            elif t in (FieldType.NUMBER, FieldType.INTEGER, FieldType.DECIMAL):
                cases.append(self._make(
                    title=f"{self._field_label(field)} 异常输入 - 极大极小数字",
                    steps=[f"在「{field.name}」输入：{10**30} 与 {-10**30}", "提交"],
                    expected="系统防止溢出，稳定处理。",
                ))
            elif t == FieldType.EMAIL:
                cases.append(self._make(
                    title=f"{self._field_label(field)} 异常输入 - 畸形邮箱",
                    steps=["输入 a..b@c..d、@、a@b@c、a b@c.com 等畸形邮箱", "提交"],
                    expected="系统严格校验邮箱格式，全部拒绝畸形输入。",
                ))

        return cases
