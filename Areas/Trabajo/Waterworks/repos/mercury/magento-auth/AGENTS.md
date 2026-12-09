# Auth Microservice (magento-auth)

- **Port:** HTTP 3000, TCP 3001
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB + MongoDB (mongoose)
- **Redis:** None assigned

## Notable
- OAuth2 auth with JWT
- Refresh token rotation (RFC 9700)
- Device fingerprint (FingerprintJS) + GeoIP security
- MFA: TOTP + WebAuthn/FIDO2 (disabled by default, `MFA_ENABLED=false`)
- Resource ownership validation (cart, address, order) via TCP
- TCP commands: `validate_session`, `get_magento_token`, `is_token_blacklisted`, `validate_access`, `validate_session_with_security`
