# Automated Vendor SLA & Performance Audit Pipeline (AV-PAP)

## Project Overview

This project serves as an Automated External Auditor to objectively measure a vendor's performance and SLA compliance. It ensures accountability using mathematical proof instead of relying solely on verbal assurances.

## Architecture

The pipeline consists of three core subsystems:

### 1. Subsystem A: Concurrent SLA Probe Engine (Go)
A high-performance Go microservice that simulates concurrent users (e.g., 50 users) accessing critical endpoints. 
- Tracks response latency down to the millisecond.
- Logs HTTP error rates (4xx, 5xx).
- Employs Goroutines for lightweight concurrency.

### 2. Subsystem B: Automated Security & Compliance Guardrail (Python)
A Python-based automated security testing (AST) suite targeting vendor infrastructure.
- Scans for exposed environment variables.
- Checks CORS configurations.
- Tests for simple injection vulnerabilities on database endpoints.

### 3. Subsystem C: Technical PM Compliance Dashboard (Postgres + Markdown)
A data aggregation pipeline mapping raw performance metrics to business-level SLA percentages.
- Powered by PostgreSQL/Turso.
- Generates an automated Markdown status report outlining production readiness module by module.
