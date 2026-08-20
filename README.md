# 测试用例设计平台（找茬引擎）

基于 Python 的本地测试用例设计平台，核心能力是从需求出发生成**高质量、高覆盖**的五类测试用例（正向 / 反向 / 发散 / 边界 / 异常），重点模拟用户的"离谱操作"。

## 功能特性

- **结构化需求建模**：功能模块 → 字段（类型/必填/范围/枚举）→ 业务规则，逐层录入
- **规则引擎生成**（策略模式）：五类策略自动推导用例，覆盖度可扩展
  - 正向场景：主流程、关键字段合法输入
  - 反向场景：违反规则、必填缺失、格式错误、越界
  - 发散场景：枚举各值、布尔分支、组合、重复提交
  - 边界场景：临界值、极值、长度边界、日期极端
  - 异常场景：注入攻击、超长轰炸、连点提交、并发、操作中断、畸形输入
- **LLM 增强接口预留**：配置 API Key 即可启用，未配置时规则引擎照常工作
- **网页分类展示**：五类用例分组呈现，支持手动补充、删除
- **一键导出**：Excel / Markdown
- **本地持久化**：SQLite 文件存储，关闭不丢数据

## 技术方案

- Flask + Flask-SQLAlchemy + SQLite
- Jinja2 + Bootstrap 5
- 自研规则引擎（策略模式，`app/services/engine/`）
- openpyxl（Excel 导出）

## 本地启动

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

浏览器访问：http://127.0.0.1:5000

## 使用流程

1. 新建需求（标题 + 完整描述）
2. 添加功能模块（如：注册表单）
3. 添加字段（类型、是否必填、范围、枚举选项）
4. 添加业务规则（如：密码至少 8 位且含字母数字）
5. 一键生成五类测试用例
6. 分类查看 / 手动补充 / 删除 / 导出

## 目录结构

```text
.
├─app
│  ├─services
│  │  ├─engine            # 规则引擎（策略模式 + LLM 接口预留）
│  │  └─exporters.py      # Excel / Markdown 导出
│  ├─templates            # 页面模板
│  └─models.py            # 数据模型
├─docs                    # 需求 / 技术 / 数据模型 / 路线图文档
├─instance/platform.db    # 本地数据库
├─config.py
├─requirements.txt
└─run.py
```

## 文档

- [需求确认](docs/requirements.md)
- [技术框架](docs/tech-stack.md)
- [数据模型](docs/data-model.md)
- [开发路线](docs/roadmap.md)
- [当前待办](docs/todo.md)
