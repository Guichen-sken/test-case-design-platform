"""规则引擎基础：策略接口、生成上下文与用例结果结构。"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List

from app.models import Category, FieldType, TestCase


@dataclass
class GenerationContext:
    """一次用例生成所需的全部上下文。"""
    requirement: object
    modules: List[object]
    fields: List[object]        # 扁平字段列表
    rules: List[object]
    llm_available: bool = False  # LLM 增强是否可用


@dataclass
class GeneratedCase:
    """生成引擎产出的用例结构（未落库）。"""
    category: str
    title: str
    preconditions: str
    steps: str
    expected_result: str
    priority: str = "P2"

    def to_model(self, requirement_id: int, source: str = "规则引擎") -> TestCase:
        return TestCase(
            requirement_id=requirement_id,
            category=self.category,
            title=self.title,
            preconditions=self.preconditions,
            steps=self.steps,
            expected_result=self.expected_result,
            priority=self.priority,
            source=source,
        )


class BaseStrategy(ABC):
    """策略基类。每个策略负责产出某一分类的用例。"""

    category: str = ""

    def __init__(self, context: GenerationContext):
        self.ctx = context

    @abstractmethod
    def generate(self) -> List[GeneratedCase]:
        """生成该策略下的全部用例。"""

    def _make(
        self,
        title: str,
        steps: List[str],
        expected: str,
        preconditions: str = "",
        priority: str = "P2",
    ) -> GeneratedCase:
        return GeneratedCase(
            category=self.category,
            title=title,
            preconditions=preconditions or "进入目标功能页面。",
            steps="\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)),
            expected_result=expected,
            priority=priority,
        )

    def _field_label(self, field) -> str:
        return f"「{field.name}」"

    def _desc(self, field) -> str:
        return (field.description or "").strip()


# 常见非法/异常输入素材（用于反向与异常策略）
SPECIAL_CHARS = [
    "' OR '1'='1",
    '" OR ""="',
    "<script>alert(1)</script>",
    "1; DROP TABLE users; --",
    "NaN",
    "Infinity",
    "null",
    "undefined",
    "\\u0000\\u0001\\u0002",
    "%00",
    "①②③④⑤",
    "  空格前后  ",
]

ULTRA_LONG_TEXT = "A" * 10000

EMOJI_TEXT = "😀🎉🚀" * 200

MIXED_CASE_TEXT = "ＡＢＣａｂｃ１２３"  # 全角字符


def boundary_values(field) -> List[str]:
    """根据字段类型与 min/max 推导边界输入值。"""
    vals = []
    ftype = field.field_type
    lo = field.min_value
    hi = field.max_value

    if ftype in (FieldType.NUMBER, FieldType.INTEGER, FieldType.DECIMAL):
        if lo is not None:
            vals.extend([str(lo), str(lo - 1) if ftype == FieldType.INTEGER else str(lo - 0.01)])
        if hi is not None:
            vals.extend([str(hi), str(hi + 1) if ftype == FieldType.INTEGER else str(hi + 0.01)])
        if lo is None and hi is None:
            vals.extend(["0", "1", "-1", "999999999"])
    elif ftype in (FieldType.TEXT, FieldType.TEXTAREA, FieldType.PASSWORD, FieldType.EMAIL, FieldType.PHONE):
        if lo is not None:
            vals.append("x" * int(lo))
            vals.append("x" * max(1, int(lo - 1)))
        if hi is not None:
            vals.append("x" * int(hi))
            vals.append("x" * (int(hi) + 1))
    return vals
