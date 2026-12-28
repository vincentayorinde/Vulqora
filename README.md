# Vulqora

**Find. Fix. Verify.**

Vulqora is an open-source application security workspace for developers, security teams, researchers and anyone learning application security. Its goal is to make assessment findings, changes between releases and remediation evidence easier to understand and review.

[Explore the workspace](https://vincentayorinde.github.io/Vulqora/) · [Report an issue](https://github.com/vincentayorinde/Vulqora/issues/new/choose) · [Contribute](CONTRIBUTING.md)

## Watch Vulqora

[Watch the product walkthrough](https://vincentayorinde.github.io/Vulqora/#video-guide) · [Download the 38-second announcement](https://vincentayorinde.github.io/Vulqora/media/announcement-v2.mp4) · [Rebuild the films](tools/video/README.md)

Both original full-HD films include spoken narration, a purpose-made instrumental soundtrack and animated demonstrations of the actual synthetic workspace. The walkthrough covers report creation, import, comparison, evidence review and the local lab. English captions and a written transcript are available on the website.

## What works today

- Interactive browser workspace with a clearly labelled synthetic assessment.
- Import and export Vulqora JSON reports, inspect findings, filter by severity and compare matching assessment scopes.
- A dependency-free Python checker that makes one HTTP request to an explicitly specified loopback origin and records missing browser security headers on a successful HTML root response.
- A reproducible local lab, with and without example security headers.

The checker reports configuration observations, not confirmed exploits. The public site does not scan remote targets. Broader scanning adapters, authenticated assessment and CI integration are planned, not implemented. This is an experimental v0.1, not a substitute for a professional security assessment.

## Assessment resources

- [Template library and browser-based report builder](https://vincentayorinde.github.io/Vulqora/templates.html)
- [Local setup guide for Windows, macOS and Linux](https://vincentayorinde.github.io/Vulqora/guide.html)
- [Editable baseline and current JSON templates](docs/templates/)
- [Finding register CSV](docs/templates/finding-register.csv) and [assessment worksheet](docs/templates/assessment-worksheet.md)

The blank JSON reports are incomplete and contain no observations. Replace placeholders with the real assessment scope and coverage. CSV and Markdown support manual preparation; only compatible JSON imports into the workspace.

## How to use Vulqora

1. [Open the workspace](https://vincentayorinde.github.io/Vulqora/workspace.html) and explore the synthetic demo.
2. Download the [sample current report](https://vincentayorinde.github.io/Vulqora/samples/current.json) and [sample baseline](https://vincentayorinde.github.io/Vulqora/samples/baseline.json), or prepare your own reports using the [report schema](docs/report-schema.md).
3. Import the current report first, followed by the baseline. The workspace compares matching declared scope and coverage.
4. Search and filter findings, open evidence and remediation guidance, then reassess. Export the current report if you need to retain it.

The public website does not perform scanning. You can generate reports using the included checker below, or contribute new report-producing adapters.

## Quickstart

Requires Python 3.11+; no external Python packages. See the [illustrated local setup guide](https://vincentayorinde.github.io/Vulqora/guide.html) for operating-system-specific commands, separate terminal sessions and troubleshooting.

```sh
git clone https://github.com/vincentayorinde/Vulqora.git
cd Vulqora
python -m vulqora.lab
```

In another terminal, from the repository root:

```sh
python -m vulqora --url http://127.0.0.1:8765 --output baseline.json
```

Stop the lab, then restart it with `python -m vulqora.lab --hardened`. Run:

```sh
python -m vulqora --url http://127.0.0.1:8765 --output current.json
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open [http://127.0.0.1:8000/workspace.html](http://127.0.0.1:8000/workspace.html), import **current.json**, then **baseline.json**. The initial lab produces four observations; the hardened example produces zero for the same four presence checks. The comparison identifies four observations no longer seen, not four proven fixes.

For confidential assessments, use the local workspace and review imported files before sharing. Reports are parsed in browser memory, never uploaded by the workspace, and not persisted by it. The hosted site itself necessarily uses GitHub Pages to deliver static files.

## Design principles

- **Evidence first:** findings distinguish observed signals from independently verified vulnerabilities.
- **Explicit scope:** compare only matching declared scope and coverage; missing findings require complete reports and subsequent verification.
- **Private report handling:** no hosted scanner, API key, telemetry or sign-up.
- **Reproducibility:** use documented report schemas, fixtures and tests.
- **Responsible use:** assess only systems you own or are explicitly authorised to assess.

Read the [report format](docs/report-schema.md), [architecture and boundaries](docs/architecture.md), [roadmap](ROADMAP.md), and [security policy](SECURITY.md).

## Contributing

Contributions are welcome: report-format improvements, reproducible fixtures, documentation, accessibility, tests, and carefully scoped scanner adapters. See [CONTRIBUTING.md](CONTRIBUTING.md), [GOVERNANCE.md](GOVERNANCE.md), and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

```sh
python -m unittest discover -s tests -v
node --test tests/test_core.mjs
```

Node.js 20+ is required for the JavaScript tests. No build step is needed for the web interface.

## License

Apache License 2.0. See [LICENSE](LICENSE).
