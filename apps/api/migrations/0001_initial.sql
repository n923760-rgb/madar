-- Initial schema candidate. Apply only to a new isolated review database.
BEGIN;

CREATE TABLE accounts (
	id VARCHAR(36) NOT NULL,
	timezone VARCHAR(100) NOT NULL,
	active BOOLEAN NOT NULL,
	PRIMARY KEY (id)
);

CREATE TABLE captures (
	id VARCHAR(36) NOT NULL,
	owner VARCHAR(36) NOT NULL,
	key VARCHAR(100) NOT NULL,
	fingerprint VARCHAR(64) NOT NULL,
	received_at VARCHAR(40) NOT NULL,
	timezone VARCHAR(100) NOT NULL,
	revision INTEGER NOT NULL,
	status VARCHAR(20) NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (owner, id),
	UNIQUE (owner, key),
	CHECK (status IN ('received','clarify','committed','reversed')),
	CHECK (revision >= 1),
	FOREIGN KEY(owner) REFERENCES accounts (id)
);

CREATE TABLE actions (
	id VARCHAR(36) NOT NULL,
	owner VARCHAR(36) NOT NULL,
	capture_id VARCHAR(36) NOT NULL,
	key VARCHAR(100) NOT NULL,
	fingerprint VARCHAR(64) NOT NULL,
	kind VARCHAR(12) NOT NULL,
	reversed_action_id VARCHAR(36),
	status VARCHAR(12) NOT NULL,
	created_at VARCHAR(40) NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (owner, id),
	UNIQUE (owner, capture_id, id),
	UNIQUE (owner, key),
	UNIQUE (owner, reversed_action_id),
	FOREIGN KEY(owner, capture_id) REFERENCES captures (owner, id),
	FOREIGN KEY(owner, capture_id, reversed_action_id) REFERENCES actions (owner, capture_id, id),
	CHECK ((kind = 'create' AND reversed_action_id IS NULL AND status IN ('committed','reversed')) OR (kind = 'reverse' AND reversed_action_id IS NOT NULL AND status = 'committed'))
);

CREATE UNIQUE INDEX uq_actions_one_create ON actions (owner, capture_id) WHERE kind = 'create';

CREATE TABLE sources (
	id VARCHAR(36) NOT NULL,
	owner VARCHAR(36) NOT NULL,
	capture_id VARCHAR(36) NOT NULL,
	key VARCHAR(100) NOT NULL,
	text TEXT NOT NULL,
	revision INTEGER NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(owner, capture_id) REFERENCES captures (owner, id),
	UNIQUE (owner, capture_id, key),
	UNIQUE (owner, capture_id, revision)
);

CREATE INDEX ix_sources_owner_capture ON sources (owner, capture_id);

CREATE TABLE records (
	id VARCHAR(36) NOT NULL,
	owner VARCHAR(36) NOT NULL,
	capture_id VARCHAR(36) NOT NULL,
	action_id VARCHAR(36) NOT NULL,
	kind VARCHAR(12) NOT NULL,
	title VARCHAR(600) NOT NULL,
	day VARCHAR(10),
	clock VARCHAR(5),
	timezone VARCHAR(100) NOT NULL,
	due_at VARCHAR(40),
	all_day BOOLEAN NOT NULL,
	active BOOLEAN NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (owner, id),
	UNIQUE (owner, capture_id),
	FOREIGN KEY(owner, capture_id, action_id) REFERENCES actions (owner, capture_id, id),
	CHECK (kind IN ('task','appointment','reminder'))
);

CREATE INDEX ix_records_owner_active_id ON records (owner, active, id);

CREATE TABLE reminder_rules (
	id VARCHAR(36) NOT NULL,
	owner VARCHAR(36) NOT NULL,
	record_id VARCHAR(36) NOT NULL,
	active BOOLEAN NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (owner, id),
	UNIQUE (owner, record_id),
	FOREIGN KEY(owner, record_id) REFERENCES records (owner, id)
);

CREATE TABLE reminder_occurrences (
	id VARCHAR(36) NOT NULL,
	owner VARCHAR(36) NOT NULL,
	rule_id VARCHAR(36) NOT NULL,
	due_at VARCHAR(40) NOT NULL,
	status VARCHAR(16) NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (owner, rule_id),
	FOREIGN KEY(owner, rule_id) REFERENCES reminder_rules (owner, id),
	CHECK (status IN ('pending','cancelled'))
);

COMMIT;
