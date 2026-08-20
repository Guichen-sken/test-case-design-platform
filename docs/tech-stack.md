# 技术框架

## 选型结论

第一版采用以下技术方案：

- Web 框架：Flask
- 数据库：SQLite
- ORM：Flask-SQLAlchemy
- 模板引擎：Jinja2
- 页面样式：Bootstrap 5
- 运行方式：本地启动，浏览器访问

## 选型原因

### Flask

- 适合快速搭建本地管理型平台
- 页面渲染和表单处理简单直接
- 后续扩展 API 或拆分模块也比较方便

### SQLite

- 非常适合个人本地工具
- 无需额外安装数据库服务
- 数据保存在本地文件中，满足关闭后不丢失的要求

## 暂不引入

- FastAPI：第一版并不需要前后端分离
- Vue/React：会显著增加前端复杂度
- MySQL/PostgreSQL：本地个人使用场景没有必要

## 后续可升级项

- Alembic：数据库迁移
- pytest：自动化测试
- openpyxl：导出 Excel
- HTMX：增强页面交互
- LLM 集成：生成更智能的测试用例
