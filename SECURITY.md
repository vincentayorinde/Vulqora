# Security policy

Vulqora is experimental. The public site is a static report viewer, not a network scanner. The initial CLI only accepts explicit HTTP loopback origins and does not follow redirects. Only assess services you own or have explicit permission to assess.

## Reporting a vulnerability

Do not post exploit details, secrets, or private assessment reports in public issues. If GitHub private vulnerability reporting is enabled, use the repository Security tab to submit a private report; otherwise contact the maintainer privately through the contact channels listed on their GitHub profile. A public issue may request a private reporting channel without disclosing sensitive details.

Include affected version, impact, minimal reproduction using a local fixture, and any suggested mitigation. Avoid collecting unnecessary data or testing third-party systems.

There is no guaranteed response SLA at this stage. The maintainer will triage reports and coordinate a fix and disclosure where appropriate.

## Limitations

The checker evaluates header presence, not policy correctness, exploitability, authentication, TLS, dependencies, or application logic. Reports are declarations, not cryptographically verified attestations. The browser cannot independently validate the underlying assessment. Use the local workspace for sensitive data.
