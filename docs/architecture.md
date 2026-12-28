# Architecture and trust boundaries

- `docs/`: static landing page, browser workspace and pure JavaScript report logic. No backend, analytics, third-party scripts or scanning requests. The user chooses local JSON files; values are rendered as text and reports remain in the browser session until exported or reloaded.
- `vulqora/`: Python checker and reproducible lab. No external dependencies. Target enforcement permits explicit IPv4/IPv6 loopback HTTP origins only, root path only, with one HTTP GET, a socket timeout and no redirects. It does not execute returned content or record response header values. Non-200 and non-HTML responses fail without a success report.
- `tests/`: deterministic fixtures and report comparison tests. CI runs Python and Node tests.

The scanner detects four missing header signals; a present header may be ineffective. Coverage excludes TLS, routes other than root, authenticated functionality, source code, dependency vulnerabilities and exploitability. A loopback origin may proxy another service: verify the lab or service is authorised before running the checker.

Future adapter proposals must define target scope, permissions, network limits, failure semantics, provenance, and fixture-based validation. Do not treat report declarations as an independent attestation.
