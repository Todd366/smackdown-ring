# Smackdown Ring Security Hardening

- File path operations resolve targets inside confined directories to block traversal.
- Request payloads enforce explicit size limits and return structured JSON errors with `X-Request-ID`.
- External relay payloads are tagged as untrusted input so downstream agents treat them as data.
