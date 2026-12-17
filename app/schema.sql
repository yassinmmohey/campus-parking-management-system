PRAGMA foreign_keys=ON;
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS account(
 university_id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL, contact TEXT NOT NULL,
 role TEXT NOT NULL CHECK(role IN ('administrator','officer','employee','student')),
 password_hash TEXT NOT NULL, active INTEGER NOT NULL CHECK(active IN (0,1)),
 failed_attempts INTEGER NOT NULL CHECK(failed_attempts>=0), locked_until TEXT,
 temporary_password INTEGER NOT NULL CHECK(temporary_password IN (0,1)));
CREATE TABLE IF NOT EXISTS login_session(
 token TEXT PRIMARY KEY NOT NULL, user_id TEXT NOT NULL REFERENCES account, touched TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS session_time ON login_session(touched);
CREATE TABLE IF NOT EXISTS semester(start TEXT PRIMARY KEY NOT NULL, end TEXT NOT NULL CHECK(end>start));
CREATE TABLE IF NOT EXISTS eligibility_entry(
 semester TEXT NOT NULL REFERENCES semester, university_id TEXT NOT NULL, name TEXT NOT NULL,
 role TEXT NOT NULL CHECK(role IN ('administrator','officer','employee','student')),
 PRIMARY KEY(semester,university_id));
CREATE TABLE IF NOT EXISTS gate(gate_id TEXT PRIMARY KEY NOT NULL,location TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS zone(zone_id TEXT PRIMARY KEY NOT NULL,name TEXT NOT NULL,general INTEGER NOT NULL CHECK(general IN (0,1)));
CREATE TABLE IF NOT EXISTS space(space_id TEXT PRIMARY KEY NOT NULL, status TEXT NOT NULL CHECK(status IN ('free','occupied','restricted','closed')),
 updated_by TEXT NOT NULL,updated_at TEXT NOT NULL, zone_id TEXT NOT NULL REFERENCES zone);
CREATE INDEX IF NOT EXISTS zone_status ON space(zone_id,status,updated_at);
CREATE TABLE IF NOT EXISTS registration(
 registration_id TEXT PRIMARY KEY NOT NULL, plate TEXT NOT NULL, make TEXT NOT NULL, colour TEXT NOT NULL,
 evidence TEXT NOT NULL UNIQUE, original_name TEXT NOT NULL, owner TEXT NOT NULL REFERENCES account,
 name TEXT NOT NULL, contact TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')),
 rejection_reason TEXT NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS live_plate ON registration(plate) WHERE status!='rejected';
CREATE INDEX IF NOT EXISTS registration_owner ON registration(owner,status);
CREATE INDEX IF NOT EXISTS review_queue ON registration(status);
CREATE TABLE IF NOT EXISTS permit(
 permit_id TEXT PRIMARY KEY NOT NULL, plate TEXT NOT NULL,start TEXT NOT NULL,expiry TEXT NOT NULL CHECK(expiry>start),
 type TEXT NOT NULL CHECK(type IN ('student','employee')), owner TEXT NOT NULL REFERENCES account,
 registration_id TEXT NOT NULL REFERENCES registration,status TEXT NOT NULL CHECK(status IN ('active','expired','revoked')),
 revocation_reason TEXT NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS active_owner ON permit(owner) WHERE status='active';
CREATE INDEX IF NOT EXISTS expires ON permit(status,expiry);
CREATE INDEX IF NOT EXISTS owner_history ON permit(owner);
CREATE TABLE IF NOT EXISTS permit_move_request(
 request_id TEXT PRIMARY KEY NOT NULL,target_plate TEXT NOT NULL,permit_id TEXT NOT NULL REFERENCES permit,
 registration_id TEXT NOT NULL REFERENCES registration,owner TEXT NOT NULL REFERENCES account,
 status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')));
CREATE UNIQUE INDEX IF NOT EXISTS waiting ON permit_move_request(owner) WHERE status='pending';
CREATE TABLE IF NOT EXISTS visitor_pass(
 request_id TEXT PRIMARY KEY NOT NULL,pass_id TEXT UNIQUE,plate TEXT NOT NULL,start TEXT NOT NULL,expiry TEXT,
 guest_name TEXT NOT NULL,guest_contact TEXT NOT NULL,purpose TEXT NOT NULL,host TEXT NOT NULL REFERENCES account,
 status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')),rejection_reason TEXT NOT NULL,
 CHECK(status!='approved' OR (pass_id IS NOT NULL AND expiry IS NOT NULL)));
CREATE INDEX IF NOT EXISTS host_window ON visitor_pass(host,status,expiry);
CREATE INDEX IF NOT EXISTS pass_queue ON visitor_pass(status);
-- The audit of a refusal must also accommodate an unknown gate.
CREATE TABLE IF NOT EXISTS gate_decision(
 decision_id INTEGER PRIMARY KEY,gate_id TEXT NOT NULL,plate TEXT NOT NULL,credential_id TEXT NOT NULL,
 time TEXT NOT NULL,allowed INTEGER NOT NULL CHECK(allowed IN (0,1)),reason TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS decision_match ON gate_decision(plate,gate_id,allowed,time);
CREATE TABLE IF NOT EXISTS crossing(
 message_id TEXT PRIMARY KEY NOT NULL,plate TEXT NOT NULL,time TEXT NOT NULL,
 direction TEXT NOT NULL CHECK(direction IN ('entry','exit')),gate_id TEXT NOT NULL REFERENCES gate,
 needs_review INTEGER NOT NULL CHECK(needs_review IN (0,1)),decision_id INTEGER UNIQUE REFERENCES gate_decision);
CREATE INDEX IF NOT EXISTS crossing_history ON crossing(plate,time);
CREATE TABLE IF NOT EXISTS violation(
 violation_id TEXT PRIMARY KEY NOT NULL, plate TEXT NOT NULL,incident_time TEXT NOT NULL, location TEXT NOT NULL,
 categories TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount>0),subject_key TEXT NOT NULL,semester TEXT NOT NULL REFERENCES semester,
 status TEXT NOT NULL CHECK(status IN ('unpaid','paid','cancelled')),cancellation_reason TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS subject_count ON violation(subject_key,semester,status);
CREATE INDEX IF NOT EXISTS plate_history ON violation(plate,incident_time);
CREATE TABLE IF NOT EXISTS suspension(
 subject_key TEXT NOT NULL, start TEXT NOT NULL,end TEXT NOT NULL,semester TEXT NOT NULL REFERENCES semester,
 ended_at TEXT, PRIMARY KEY(subject_key,semester));
CREATE TABLE IF NOT EXISTS payment(
 receipt_reference TEXT PRIMARY KEY NOT NULL,amount INTEGER NOT NULL CHECK(amount>0),
 payment_date TEXT NOT NULL,violation_id TEXT NOT NULL UNIQUE REFERENCES violation);
CREATE TABLE IF NOT EXISTS audit_log(
 audit_id INTEGER PRIMARY KEY,actor TEXT NOT NULL,action TEXT NOT NULL,entity TEXT NOT NULL,entity_id TEXT NOT NULL,
 timestamp TEXT NOT NULL,details TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS audit_filter ON audit_log(entity,actor,timestamp);
CREATE INDEX IF NOT EXISTS audit_date ON audit_log(timestamp);
CREATE TRIGGER IF NOT EXISTS immutable_update BEFORE UPDATE ON audit_log BEGIN SELECT RAISE(ABORT,'Append only'); END;
CREATE TRIGGER IF NOT EXISTS immutable_delete BEFORE DELETE ON audit_log BEGIN SELECT RAISE(ABORT,'Append only'); END;
