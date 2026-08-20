"""LLM 增强接口（预留）。

当前返回 None，表示 LLM 不可用，规则引擎照常工作。
后续接入 LLM（如 OpenAI / DeepSeek / 本地模型）时：
1. 在 .env 配置 API Key 与模型名；
2. 实现 `LlmProvider.is_available()` 与 `LlmProvider.enhance(...)`；
3. 生成引擎会自动调用增强，并把 LLM 产出的用例合并进结果。
"""
import os
from typing import List

from app.services.engine.base import GeneratedCase, GenerationContext


class LlmProvider:
    """LLM 用例增强提供者（预留骨架）。"""

    name = "llm-provider"

    @classmethod
    def is_available(cls) -> bool:
        # 预留：读取环境变量判断是否配置了 LLM 服务
        return bool(os.getenv("LLM_API_KEY"))

    @classmethod
    def enhance(cls, context: GenerationContext) -> List[GeneratedCase]:
        """根据需求上下文，让 LLM 生成补充用例（如发散场景、业务盲点）。

        TODO: 接入真实 LLM 调用：
        1. 把 requirement 描述、模块、字段、规则序列化为提示词；
        2. 调用 LLM 返回结构化用例列表；
        3. 将结果解析为 GeneratedCase 并返回。
        """
        if not cls.is_available():
            return []
        # 预留实现位置
        return []
