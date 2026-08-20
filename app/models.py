from datetime import datetime

from app import db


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

    cases = db.relationship(
        "TestCase",
        back_populates="requirement",
        cascade="all, delete-orphan",
        order_by="TestCase.created_at.desc()",
    )


class TestCase(db.Model):
    __tablename__ = "test_cases"

    id = db.Column(db.Integer, primary_key=True)
    requirement_id = db.Column(
        db.Integer, db.ForeignKey("requirements.id"), nullable=False
    )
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
