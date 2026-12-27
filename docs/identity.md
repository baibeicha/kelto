# Identity and access

Accepted architecture for the simulator. The services and Flecta extension are planned work.

## Browser sign-in

1. The [Go BFF](../services/bff-service) serves the compiled React application. Web and Operations use distinct origins, redirect URIs, client registrations and sessions.
2. The BFF starts Authorization Code with PKCE S256. Bind state, nonce and verifier to a short-lived sign-in attempt. The browser visits the SSO origin, where the SSO session can be reused subject to the target application's policy.
3. On callback the BFF validates state, redeems the code as a confidential client and validates the ID token including issuer, audience and nonce. Keep tokens server-side. Rotate the opaque browser session identifier on login. Use host-only Secure, HttpOnly cookies with an appropriate SameSite policy and CSRF protection for state changes.
4. The BFF sends the API access token through Gateway to the target REST handler. Enforce audience and permissions at the API. Internal synchronous calls remain gRPC. A shared login never grants operator privileges by itself.

## Framework boundary

Develop reusable OAuth authorization server and OIDC provider functionality as a Flecta extension. Its protocol layer covers client validation, authorization codes, PKCE, token issuance and revocation, discovery and JWKS. Expose adapters for client storage, signing, sessions and user authentication. Keep the existing OIDC client and resource-server roles distinct.

[Kelto SSO](../services/sso-service) hosts the extension and supplies the login UI, identities, MFA, client registrations, roles, persistence and audit. Keep KYC and banking policies outside Flecta.

## Person identity

Use one immutable UUIDv7 per physical person. Preserve it across the simulation, SSO, customer profiles and downstream references. For the initial one-identity-per-person model:

| Reference | Meaning |
| --- | --- |
| person_id, identities.id, customers.id | Same UUID when the respective row exists |
| First-party user token sub | Same UUID as a string, interpreted under the trusted issuer |
| Personal account customer_id | Owner's person ID |
| Transfer initiator_id | Acting person, who may represent an organization |
| Organization membership | Pair person_id with an independent organization_id |

Accounts, credentials, sessions, service principals and organizations have separate identifiers. Never recycle person IDs. Keep records independent across databases. Blocking login does not itself freeze a bank account.

For generated people, Economy creates the ID once and retains the mapping for replay. For a new self-registration, SSO assigns the ID once when creating the person. For an existing simulated person, require a verified, single-use enrollment binding before attaching login credentials. Never accept a raw UUID as proof of ownership. Make retries idempotent and reject duplicate bindings. A customer profile can precede login, and an employee can sign in without a customer profile.

## Local authorization

Use embedded policy libraries for Go, Java and Python as APIs are implemented. No network policy service is required. Share a versioned decision contract and test fixtures across languages. Each service supplies authoritative domain attributes and owns its policies. Deny by default when required inputs are absent.

- RBAC checks permission for the action. ABAC checks ownership, organization membership, resource status and authentication context as applicable.
- For a transfer, verify the caller's authority over the source account even if the token grants transfers:create. A delegate's ID may differ from the account owner. Ledger still enforces balance and posting invariants.
- Test the same cases across implementations: owner allowed, stranger denied, revoked delegation denied, customer denied Operations access and missing required attributes denied.

## MFA and recovery

Support TOTP and WebAuthn passkeys. For WebAuthn require user verification and validate the challenge, origin, RP ID, signature and verification flag. Fingerprint verification happens on the phone when supported and configured. The device may use a PIN or another local method. Store the credential ID and public key. Biometric samples stay on the device.

Protect TOTP seeds with encryption, limit attempts and prevent reuse of accepted codes. Require fresh verification for changes to factors. Issue single-use recovery codes stored as hashes and audit recovery. Keep sign-in separate from confirmation of a specific transfer.

## Onboarding

| Stage | Deliverable | Acceptance check |
| --- | --- | --- |
| 1. Registration | Email verification, credentials, sign-in and recovery | Login works before banking privileges are granted |
| 2. Synthetic profile | Create or link a simulated person and generate virtual documents | Retrying keeps the same UUID and creates no duplicate customer |
| 3. Virtual KYC | Verify simulated documents and evaluate risk, starting with deterministic rules | Pending or denied checks cannot open an account |
| 4. Agreement and activation | Record acceptance of versioned simulated terms and request account opening | Duplicate submissions create one account for the onboarding request |

Use synthetic data only. Keep identity status, KYC status and account status independent. Add predictive risk scoring once labeled simulation data is available.
