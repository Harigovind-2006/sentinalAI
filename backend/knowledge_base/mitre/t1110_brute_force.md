# MITRE ATT&CK T1110 - Brute Force

## Overview
Adversaries may use brute force techniques to gain access to accounts when passwords are unknown or when password hashes are obtained.

## Detection Indicators
- Multiple failed authentication attempts from a single source IP in a short time window.
- Repeated failed logins followed by a successful login from an unusual or external IP address.

## Defensive Recommendations (NIST SP 800-61 / CISA)
1. Enforce multi-factor authentication (MFA) on all external-facing and privileged accounts.
2. Implement account lockout or progressive rate-limiting after consecutive failed attempts.
3. Rotate credentials and revoke active sessions if a successful login follows brute-force activity.
