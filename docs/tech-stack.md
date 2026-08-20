# 技术框架

## 选型结论

- Web 框架：Flask
- 数据库：SQLite
- ORM：Flask-SQLAlchemy
- 模板引擎：Jinja2
- 页面样式：Bootstrap 5
- 用例生成：自研规则引擎（策略模式）
- Excel 导出：openpyxl
- 运行方式：本地启动，浏览器访问

## 规则引擎架构

位于 `app/services/engine/`，采用策略模式，五类策略各一：

| 模块 | 职责 |
| --- | --- |
| `base.py` | 策略基类、生成上下文、GeneratedCase 结构、通用素材 |
| `strategies.py` | 正向/反向/发散/边界/异常 五类策略实现 |
| `generator.py` | 引擎入口：组合策略、去重、LLM 增强钩子 |
| `llm_provider.py` | LLM 增强接口（预留，当前未启用） |

生成流程：

```
需求 → GenerationContext(模块/字段/规则)
     → Positive → Reverse → Divergent → Boundary → Exception
     → LLM 增强（可选）
     → 去重 → GeneratedCase 列表 → 落库
```

## LLM 增强接口（预留）

`LlmProvider` 已提供接口骨架：

- 配置 `LLM_API_KEY` 环境变量后自动启用
- 实现 `enhance()` 即可将 LLM 产出的补充用例合并进结果
- 未配置时规则引擎照常工作，不影响主流程

## 选型原因

- Flask：适合本地管理型平台，页面与表单处理直接
- SQLite：零部署、本地文件持久化，满足关闭不丢数据
- 策略模式引擎：五类场景解耦，覆盖度可扩展（新增策略即新增一个类）
- 结构化建模：模块 → 字段 → 规则 逐层录入，让引擎能精确推导边界/反向/异常用例

## 暂不引入

- FastAPI / Vue / React：本地单机场景无需前后端分离
- MySQL / PostgreSQL：SQLite 足够

## 后续可升级项

- Alembic：数据库迁移
- pytest：自动化测试
- LLM 深度集成：业务盲点挖掘、自然语言需求自动解析
- Hypothesis 风格属性生成：随机化输入探索
- 用例执行状态跟踪（通过/失败/阻塞）
