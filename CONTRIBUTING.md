# Contributing to Vulqora

Start with an issue to describe the problem, expected behaviour, and evidence. Small fixes to documentation or tests can go directly to a pull request.

1. Fork the repository and create a descriptive branch.
2. Read the architecture and report schema before modifying assessment logic.
3. Add tests and synthetic or loopback fixtures for changes. Never include credentials, private URLs, personal information or unredacted customer reports.
4. Run `python -m unittest discover -s tests -v` and `node --test tests/test_core.mjs`.
5. Open a pull request describing the motivation, changes, test results, limitations and screenshots for visual changes.

New scanner adapters require a proposal covering explicit target authorisation, scope enforcement, resource bounds, evidence semantics, failure handling, and a reproducible local test. No arbitrary remote scanning functionality or exploit payloads belong in the public Pages site.

Use the issue tracker for general defects and ideas. Use the private channel described in SECURITY.md for vulnerabilities in Vulqora itself.

By submitting contributions, you agree to license them under Apache-2.0 and confirm that you have the right to do so.
