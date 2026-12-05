-- Explicit provider identity links. Preserve internal account IDs and history.
BEGIN;

CREATE TABLE external_identities (
	issuer VARCHAR(512) NOT NULL,
	subject VARCHAR(255) NOT NULL,
	account_id VARCHAR(36) NOT NULL,
	active BOOLEAN NOT NULL,
	PRIMARY KEY (issuer, subject),
	FOREIGN KEY(account_id) REFERENCES accounts (id)
);

COMMIT;
