"""Initial relational contract; no implicit schema creation in the API."""

from sqlalchemy import (
    String,
    Text,
    Integer,
    Boolean,
    ForeignKey,
    ForeignKeyConstraint,
    UniqueConstraint,
    CheckConstraint,
    Index,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = 'accounts'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    timezone: Mapped[str] = mapped_column(String(100))
    active: Mapped[bool] = mapped_column(Boolean)


class ExternalIdentity(Base):
    __tablename__ = 'external_identities'
    issuer: Mapped[str] = mapped_column(String(512), primary_key=True)
    subject: Mapped[str] = mapped_column(String(255), primary_key=True)
    account_id: Mapped[str] = mapped_column(ForeignKey('accounts.id'))
    active: Mapped[bool] = mapped_column(Boolean)


class Capture(Base):
    __tablename__ = 'captures'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner: Mapped[str] = mapped_column(ForeignKey('accounts.id'))
    key: Mapped[str] = mapped_column(String(100))
    fingerprint: Mapped[str] = mapped_column(String(64))
    received_at: Mapped[str] = mapped_column(String(40))
    timezone: Mapped[str] = mapped_column(String(100))
    revision: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20))
    __table_args__ = (
        UniqueConstraint('owner', 'id'),
        UniqueConstraint('owner', 'key'),
        CheckConstraint("status IN ('received','clarify','committed','reversed')"),
        CheckConstraint('revision >= 1'),
    )


class Source(Base):
    __tablename__ = 'sources'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner: Mapped[str] = mapped_column(String(36))
    capture_id: Mapped[str] = mapped_column(String(36))
    key: Mapped[str] = mapped_column(String(100))
    text: Mapped[str] = mapped_column(Text)
    revision: Mapped[int] = mapped_column(Integer)
    __table_args__ = (
        ForeignKeyConstraint(['owner', 'capture_id'], ['captures.owner', 'captures.id']),
        UniqueConstraint('owner', 'capture_id', 'key'),
        UniqueConstraint('owner', 'capture_id', 'revision'),
    )


class Action(Base):
    __tablename__ = 'actions'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner: Mapped[str] = mapped_column(String(36))
    capture_id: Mapped[str] = mapped_column(String(36))
    key: Mapped[str] = mapped_column(String(100))
    fingerprint: Mapped[str] = mapped_column(String(64))
    kind: Mapped[str] = mapped_column(String(12))
    reversed_action_id: Mapped[str | None] = mapped_column(String(36))
    status: Mapped[str] = mapped_column(String(12))
    created_at: Mapped[str] = mapped_column(String(40))
    __table_args__ = (
        UniqueConstraint('owner', 'id'),
        UniqueConstraint('owner', 'capture_id', 'id'),
        UniqueConstraint('owner', 'key'),
        UniqueConstraint('owner', 'reversed_action_id'),
        ForeignKeyConstraint(['owner', 'capture_id'], ['captures.owner', 'captures.id']),
        ForeignKeyConstraint(
            ['owner', 'capture_id', 'reversed_action_id'],
            ['actions.owner', 'actions.capture_id', 'actions.id'],
        ),
        CheckConstraint(
            "(kind = 'create' AND reversed_action_id IS NULL AND status IN ('committed','reversed')) OR (kind = 'reverse' AND reversed_action_id IS NOT NULL AND status = 'committed')"
        ),
    )


class Record(Base):
    __tablename__ = 'records'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner: Mapped[str] = mapped_column(String(36))
    capture_id: Mapped[str] = mapped_column(String(36))
    action_id: Mapped[str] = mapped_column(String(36))
    kind: Mapped[str] = mapped_column(String(12))
    title: Mapped[str] = mapped_column(String(600))
    day: Mapped[str | None] = mapped_column(String(10))
    clock: Mapped[str | None] = mapped_column(String(5))
    timezone: Mapped[str] = mapped_column(String(100))
    due_at: Mapped[str | None] = mapped_column(String(40))
    all_day: Mapped[bool] = mapped_column(Boolean)
    active: Mapped[bool] = mapped_column(Boolean)
    __table_args__ = (
        UniqueConstraint('owner', 'id'),
        UniqueConstraint('owner', 'capture_id'),
        ForeignKeyConstraint(
            ['owner', 'capture_id', 'action_id'],
            ['actions.owner', 'actions.capture_id', 'actions.id'],
        ),
        CheckConstraint("kind IN ('task','appointment','reminder')"),
    )


class Rule(Base):
    __tablename__ = 'reminder_rules'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner: Mapped[str] = mapped_column(String(36))
    record_id: Mapped[str] = mapped_column(String(36))
    active: Mapped[bool] = mapped_column(Boolean)
    __table_args__ = (
        UniqueConstraint('owner', 'id'),
        UniqueConstraint('owner', 'record_id'),
        ForeignKeyConstraint(['owner', 'record_id'], ['records.owner', 'records.id']),
    )


class Occurrence(Base):
    __tablename__ = 'reminder_occurrences'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner: Mapped[str] = mapped_column(String(36))
    rule_id: Mapped[str] = mapped_column(String(36))
    due_at: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(16))
    __table_args__ = (
        UniqueConstraint('owner', 'rule_id'),  # single one-shot occurrence; recurrence later
        ForeignKeyConstraint(['owner', 'rule_id'], ['reminder_rules.owner', 'reminder_rules.id']),
        CheckConstraint("status IN ('pending','cancelled')"),
    )


Index('ix_records_owner_active_id', Record.owner, Record.active, Record.id)
Index('ix_sources_owner_capture', Source.owner, Source.capture_id)

Index(
    "uq_actions_one_create",
    Action.owner,
    Action.capture_id,
    unique=True,
    postgresql_where=text("kind = 'create'"),
    sqlite_where=text("kind = 'create'"),
)
