"""用例生成引擎入口：组合五类策略，并预留 LLM 增强。"""
from typing import List

from app.services.engine.base import GeneratedCase, GenerationContext
from app.services.engine.strategies import (
    BoundaryStrategy,
    DivergentStrategy,
    ExceptionStrategy,
    PositiveStrategy,
    ReverseStrategy,
)
from app.services.engine.llm_provider import LlmProvider


def build_context(requirement) -> GenerationContext:
    """从需求对象构造生成上下文。"""
    return GenerationContext(
        requirement=requirement,
        modules=requirement.modules,
        fields=requirement.fields,
        rules=requirement.rules,
        llm_available=LlmProvider.is_available(),
    )


def generate_cases(requirement) -> List[GeneratedCase]:
    """按五类策略依次生成用例，并按优先级去重标题。"""
    ctx = build_context(requirement)

    strategies = [
        PositiveStrategy(ctx),
        ReverseStrategy(ctx),
        DivergentStrategy(ctx),
        BoundaryStrategy(ctx),
        ExceptionStrategy(ctx),
    ]

    cases: List[GeneratedCase] = []
    for strategy in strategies:
        cases.extend(strategy.generate())

    # LLM 增强（预留，当前不可用则跳过）
    if ctx.llm_available:
        cases.extend(LlmProvider.enhance(ctx))

    return dedupe_cases(cases)


def dedupe_cases(cases: List[GeneratedCase]) -> List[GeneratedCase]:
    """按 (分类, 标题) 去重，保证不会生成重复用例。"""
    seen = set()
    result = []
    for case in cases:
        key = (case.category, case.title)
        if key in seen:
            continue
        seen.add(key)
        result.append(case)
    return result
