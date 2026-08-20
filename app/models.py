from datetime import datetime
import json

from app import db


# 用例分类（正向 / 反向 / 发散 / 边界 / 异常）
class Category:
    POSITIVE = "positive"      # 正向：符合需求的主流程与正常输入
    REVERSE = "reverse"        # 反向：违反需求规则、非法输入
    DIVERGENT = "divergent"    # 发散：不同变体、分支组合、多路径
    BOUNDARY = "boundary"      # 边界：临界值、极值、临界条件
    EXCEPTION = "exception"    # 异常：用户的离谱操作、非常规操作

    ALL = [POSITIVE, REVERSE, DIVERGENT, BOUNDARY, EXCEPTION]
    LABELS = {
        POSITIVE: "正向场景",
        REVERSE: "反向场景",
        DIVERGENT: "发散场景",
        BOUNDARY: "边界场景",
        EXCEPTION: "异常场景",
    }


# 字段类型
class FieldType:
    TEXT = "text"
    NUMBER = "number"
    INTEGER = "integer"
    DECIMAL = "decimal"
    DATE = "date"
    DATETIME = "datetime"
    BOOLEAN = "boolean"
    ENUM = "enum"
    EMAIL = "email"
    PHONE = "phone"
    PASSWORD = "password"
    TEXTAREA = "textarea"

    ALL = [
        TEXT, NUMBER, INTEGER, DECIMAL, DATE, DATETIME,
        BOOLEAN, ENUM, EMAIL, PHONE, PASSWORD, TEXTAREA,
    ]
    LABELS = {
        TEXT: "文本",
        NUMBER: "数字",
        INTEGER: "整数",
        DECIMAL: "小数",
        DATE: "日期",
        DATETIME: "日期时间",
        BOOLEAN: "布尔",
        ENUM: "枚举",
        EMAIL: "邮箱",
        PHONE: "手机号",
        PASSWORD: "密码",
        TEXTAREA: "长文本",
    }


class Requirement(db.Model):
    __tablename__ = "requirements"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(100), nullable=False, default="手动录入")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    modules = db.relationship(
        "Module",
        back_populates="requirement",
        cascade="all, delete-orphan",
        order_by="Module.sort_order",
    )
    rules = db.relationship(
        "Rule",
        back_populates="requirement",
        cascade="all, delete-orphan",
    )
    cases = db.relationship(
        "TestCase",
        back_populates="requirement",
        cascade="all, delete-orphan",
        order_by="TestCase.created_at.desc()",
    )

    @property
    def fields(self):
        """获取需求下所有模块的字段（扁平列表）。"""
        return [f for m in self.modules for f in m.fields]


class Module(db.Model):
    __tablename__ = "modules"

    id = db.Column(db.Integer, primary_key=True)
    requirement_id = db.Column(
        db.Integer, db.ForeignKey("requirements.id"), nullable=False
    )
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    requirement = db.relationship("Requirement", back_populates="modules")
    fields = db.relationship(
        "Field",
        back_populates="module",
        cascade="all, delete-orphan",
        order_by="Field.sort_order",
    )


class Field(db.Model):
    __tablename__ = "fields"

    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey("modules.id"), nullable=False)
    name = db.Column(db.String(200), nullable=False)        # 字段名，如 用户名
    field_type = db.Column(db.String(50), nullable=False, default=FieldType.TEXT)
    required = db.Column(db.Boolean, nullable=False, default=False)
    min_value = db.Column(db.Float, nullable=True)          # 数字/长度最小值
    max_value = db.Column(db.Float, nullable=True)          # 数字/长度最大值
    enum_values = db.Column(db.Text, nullable=True)         # 枚举选项，JSON 数组
    placeholder = db.Column(db.String(200), default="")
    description = db.Column(db.Text, default="")            # 字段业务说明/规则
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    module = db.relationship("Module", back_populates="fields")

    @property
    def enum_options(self):
        if not self.enum_values:
            return []
        try:
            return json.loads(self.enum_values)
        except (json.JSONDecodeError, TypeError):
            return []


class Rule(db.Model):
    __tablename__ = "rules"

    id = db.Column(db.Integer, primary_key=True)
    requirement_id = db.Column(
        db.Integer, db.ForeignKey("requirements.id"), nullable=False
    )
    content = db.Column(db.Text, nullable=False)  # 业务规则描述，如“密码至少 8 位且含字母数字”
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    requirement = db.relationship("Requirement", back_populates="rules")


class TestCase(db.Model):
    __tablename__ = "test_cases"

    id = db.Column(db.Integer, primary_key=True)
    requirement_id = db.Column(
        db.Integer, db.ForeignKey("requirements.id"), nullable=False
    )
    category = db.Column(db.String(30), nullable=False, default=Category.POSITIVE)
    title = db.Column(db.String(200), nullable=False)
    preconditions = db.Column(db.Text, nullable=False)
    steps = db.Column(db.Text, nullable=False)
    expected_result = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), nullable=False, default="P2")
    source = db.Column(db.String(50), nullable=False, default="系统生成")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    requirement = db.relationship("Requirement", back_populates="cases")
