# 测试用例设计平台

这是一个基于 Python 的本地测试用例设计平台，面向个人使用场景。

当前版本支持：

- 录入并保存需求
- 基于需求一键生成基础测试用例
- 手动新增测试用例
- 将需求和测试用例保存到本地 SQLite 数据库
- 关闭程序后再次启动，历史数据仍然保留

## 技术方案

- Flask
- Flask-SQLAlchemy
- SQLite
- Jinja2
- Bootstrap 5

## 本地启动

1. 创建虚拟环境

```bash
python -m venv .venv
```

2. 激活虚拟环境

```bash
.venv\Scripts\activate
```

3. 安装依赖

```bash
pip install -r requirements.txt
```

4. 启动项目

```bash
python run.py
```

5. 浏览器访问

```text
http://127.0.0.1:5000
```

## 数据存储

本地数据默认保存在：

```text
instance/platform.db
```

## 目录结构

```text
.
├─app
│  ├─services
│  ├─static
│  └─templates
├─docs
├─instance
├─config.py
├─requirements.txt
└─run.py
```

## 下一步建议

- 增加需求编辑、删除
- 增加测试用例编辑、删除
- 增加 Excel 导出
- 增加更智能的用例生成策略
- 后续接入 Git 和远程仓库管理
