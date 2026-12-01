# Integration guide

The Ring treats provider connections as adapters, not as direct identities.

## Adapter contract

A future adapter must support:

1. Registration and verification.
2. Participant identity resolution.
3. Connection status reporting.
4. Explicit message publish/import operations.
5. Source session reference creation.
6. Ring context retrieval and response export.
7. Selective asset submission.
8. Pause and disconnect operations.
9. Redaction and permission enforcement.

## Connection labels

- `manual_relay`: message imported/exported through an explicit human-controlled relay.
- `browser_mediated`: browser automation or extension flow with user authorisation.
- `official_integration`: provider integration verified through official interfaces.
- `api_replica`: API model endpoint; not a representation of the provider's original user session.
- `placeholder`: registered identity with no live technical connection.

## Not implemented

No provider credentials or integrations are included. Do not enable direct provider access until provider support and user authorisation are verified.
