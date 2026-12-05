"""Owner-scoped transaction boundary for one explicitly confirmed text record.
No AI execution endpoint. Account-row lock serializes writes per account in PG.
"""

import hashlib
import json
from datetime import date, datetime, time, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from sqlalchemy import select
from .models import Account, Capture, Source, Action, Record, Rule, Occurrence


class Failure(Exception):
    def __init__(self, code, status=409):
        self.code, self.status = code, status


def uid():
    return str(uuid4())


def now():
    return datetime.now(timezone.utc)


def hash_payload(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()
    ).hexdigest()


def account(db, owner, write=False):
    q = select(Account).where(Account.id == owner, Account.active.is_(True))
    a = db.scalar(q.with_for_update() if write else q)
    if not a:
        raise Failure('authentication_required', 401)
    return a


def owned(db, model, owner, ident):
    row = db.scalar(select(model).where(model.owner == owner, model.id == ident))
    if row is None:
        raise Failure('not_found', 404)
    return row


def capture_view(db, c):
    sources = db.scalars(
        select(Source)
        .where(Source.owner == c.owner, Source.capture_id == c.id)
        .order_by(Source.revision)
    ).all()
    return {
        'id': c.id,
        'status': c.status,
        'revision': c.revision,
        'received_at': c.received_at,
        'timezone': c.timezone,
        'sources': [{'id': s.id, 'text': s.text} for s in sources],
    }


def ingest(db, owner, p):
    a = account(db, owner, True)
    fp = hash_payload({'text': p.text})
    c = db.scalar(select(Capture).where(Capture.owner == owner, Capture.key == p.key))
    if c:
        if c.fingerprint != fp:
            raise Failure('idempotency_conflict')
        return capture_view(db, c)
    try:
        ZoneInfo(a.timezone)
    except (ValueError, ZoneInfoNotFoundError):
        raise Failure('invalid_account_timezone', 422)
    c = Capture(
        id=uid(),
        owner=owner,
        key=p.key,
        fingerprint=fp,
        received_at=now().isoformat(),
        timezone=a.timezone,
        revision=1,
        status='received',
    )
    db.add(c)
    db.flush()
    db.add(Source(id=uid(), owner=owner, capture_id=c.id, key=p.key, text=p.text, revision=1))
    db.flush()
    return capture_view(db, c)


def clarify(db, owner, cid, p):
    account(db, owner, True)
    c = owned(db, Capture, owner, cid)
    s = db.scalar(
        select(Source).where(Source.owner == owner, Source.capture_id == cid, Source.key == p.key)
    )
    if s:
        # The original ingest key is not a clarification key.
        if p.key == c.key or s.text != p.text or s.revision != p.expected_revision + 1:
            raise Failure('idempotency_conflict')
        return capture_view(db, c)
    if c.status not in ('received', 'clarify'):
        raise Failure('capture_closed')
    if c.revision != p.expected_revision:
        raise Failure('stale_revision')
    if (
        c.revision >= 10
        or sum(
            len(x)
            for x in db.scalars(
                select(Source.text).where(Source.owner == owner, Source.capture_id == cid)
            )
        )
        + len(p.text)
        > 100000
    ):
        raise Failure('source_limit', 422)
    db.add(
        Source(
            id=uid(), owner=owner, capture_id=cid, key=p.key, text=p.text, revision=c.revision + 1
        )
    )
    c.revision += 1
    c.status = 'clarify'
    db.flush()
    return capture_view(db, c)


def validated_time(p, tz):
    day = None
    due = None
    try:
        if p.day:
            day = date.fromisoformat(p.day)
        if p.clock and not day:
            raise ValueError()
        if p.all_day and (not day or p.clock):
            raise ValueError()
        if p.kind == 'appointment' and (not day or (not p.all_day and not p.clock)):
            raise ValueError()
        if p.clock:
            naive = datetime.combine(day, time.fromisoformat(p.clock))
            zone = ZoneInfo(tz)
            candidates = {
                naive.replace(tzinfo=zone, fold=f).astimezone(timezone.utc) for f in (0, 1)
            }
            candidates = {v for v in candidates if v.astimezone(zone).replace(tzinfo=None) == naive}
            if len(candidates) != 1:
                raise Failure('ambiguous_or_nonexistent_time', 422)
            due = candidates.pop()
        if p.kind == 'reminder' or p.reminder_requested:
            if due is None:
                raise Failure('reminder_time_required', 422)
            if due <= now():
                raise Failure('past_reminder', 422)
    except (ValueError, OverflowError, ZoneInfoNotFoundError):
        raise Failure('invalid_datetime', 422) from None
    return due.isoformat() if due else None


def existing_action(db, owner, key, fp):
    a = db.scalar(select(Action).where(Action.owner == owner, Action.key == key))
    if a and a.fingerprint != fp:
        raise Failure('idempotency_conflict')
    return a


def receipt(db, a):
    record = db.scalar(
        select(Record).where(Record.owner == a.owner, Record.capture_id == a.capture_id)
    )
    rule = (
        db.scalar(select(Rule).where(Rule.owner == a.owner, Rule.record_id == record.id))
        if record
        else None
    )
    return {
        'action_id': a.id,
        'kind': a.kind,
        'status': a.status,
        'capture_id': a.capture_id,
        'record_id': record.id if record else None,
        'record_active': record.active if record else False,
        'reminder_configured': bool(rule and rule.active),
        'delivery': 'not_implemented',
    }


def confirm(db, owner, cid, p):
    a_account = account(db, owner, True)
    c = owned(db, Capture, owner, cid)
    fp = hash_payload({'kind': 'create', 'capture_id': cid, 'payload': p.model_dump()})
    old = existing_action(db, owner, p.key, fp)
    if old:
        return receipt(db, old)
    if c.status not in ('received', 'clarify'):
        raise Failure('capture_closed')
    if c.revision != p.expected_revision:
        raise Failure('stale_revision')
    if a_account.timezone != c.timezone:
        raise Failure('timezone_changed')
    due = validated_time(p, c.timezone)
    a = Action(
        id=uid(),
        owner=owner,
        capture_id=cid,
        key=p.key,
        fingerprint=fp,
        kind='create',
        status='committed',
        created_at=now().isoformat(),
    )
    db.add(a)
    db.flush()
    r = Record(
        id=uid(),
        owner=owner,
        capture_id=cid,
        action_id=a.id,
        kind=p.kind,
        title=p.title,
        day=p.day,
        clock=p.clock,
        timezone=c.timezone,
        due_at=due,
        all_day=p.all_day,
        active=True,
    )
    db.add(r)
    db.flush()
    if p.kind == 'reminder' or p.reminder_requested:
        rule = Rule(id=uid(), owner=owner, record_id=r.id, active=True)
        db.add(rule)
        db.flush()
        db.add(Occurrence(id=uid(), owner=owner, rule_id=rule.id, due_at=due, status='pending'))
    c.status = 'committed'
    c.revision += 1
    db.flush()
    return receipt(db, a)


def reverse(db, owner, aid, p):
    account(db, owner, True)
    a = owned(db, Action, owner, aid)
    if a.kind != 'create':
        raise Failure('not_reversible')
    fp = hash_payload({'kind': 'reverse', 'target': aid, 'key': p.key})
    old = existing_action(db, owner, p.key, fp)
    if old:
        return receipt(db, old)
    if a.status == 'reversed':
        raise Failure('already_reversed')
    c = owned(db, Capture, owner, a.capture_id)
    r = db.scalar(select(Record).where(Record.owner == owner, Record.action_id == aid))
    if not r or not r.active or c.status != 'committed':
        raise Failure('not_reversible')
    rev = Action(
        id=uid(),
        owner=owner,
        capture_id=c.id,
        key=p.key,
        fingerprint=fp,
        kind='reverse',
        status='committed',
        reversed_action_id=aid,
        created_at=now().isoformat(),
    )
    db.add(rev)
    r.active = False
    a.status = 'reversed'
    c.status = 'reversed'
    c.revision += 1
    rule = db.scalar(select(Rule).where(Rule.owner == owner, Rule.record_id == r.id))
    if rule:
        rule.active = False
        occ = db.scalar(
            select(Occurrence).where(Occurrence.owner == owner, Occurrence.rule_id == rule.id)
        )
        if occ is None:
            raise Failure('storage_unavailable_retry_same_key', 503)
        occ.status = 'cancelled'
    db.flush()
    return receipt(db, rev)


def record_view(r):
    return {
        k: getattr(r, k)
        for k in (
            'id',
            'capture_id',
            'action_id',
            'kind',
            'title',
            'day',
            'clock',
            'timezone',
            'due_at',
            'all_day',
            'active',
        )
    }
