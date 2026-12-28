"""Perform one non-invasive HTTP response configuration check on an explicit loopback target."""
import argparse
from datetime import datetime, timezone
import http.client
import json
from pathlib import Path
from urllib.parse import urlsplit


def target(url: str):
    """No external targets, credentials, paths, query strings or redirects."""
    u = urlsplit(url)
    if (u.scheme != "http" or u.netloc == "" or
            u.hostname not in ("127.0.0.1", "::1") or
            u.username is not None or u.password is not None or
            u.path not in ("", "/") or u.query or u.fragment):
        raise ValueError("Use an explicit HTTP loopback origin: http://127.0.0.1:PORT")
    port = 80 if u.port is None else u.port
    if not 1 <= port <= 65535:
        raise ValueError("Invalid port")
    return u.hostname, port, f"http://{'[::1]' if u.hostname == '::1' else u.hostname}:{port}"


def inspect_headers(headers, asset):
    """Record missing hardening signals only; these are context-dependent advisories."""
    names = {name.lower(): value for name, value in headers}
    checks = [
        ("header-csp", "Content Security Policy not observed", "content-security-policy",
         "medium", "Review the application's script and resource policy; configure an appropriate Content-Security-Policy if relevant."),
        ("header-content-type", "MIME type protection not observed", "x-content-type-options",
         "low", "Review whether X-Content-Type-Options: nosniff is appropriate for this response."),
        ("header-referrer", "Referrer Policy not observed", "referrer-policy",
         "low", "Review the referrer policy for the application and set a suitable policy."),
        ("header-permissions", "Permissions Policy not observed", "permissions-policy",
         "info", "Review whether explicit browser feature restrictions are appropriate."),
    ]
    findings = []
    is_html = "text/html" in names.get("content-type", "").lower()
    if not is_html:
        return findings
    for code, title, name, severity, guidance in checks:
        if not names.get(name, "").strip():
            findings.append({
                "id": code, "title": title, "severity": severity,
                "asset": asset, "location": "/", "source": "vulqora-local-headers",
                "evidence": f"Header {name} was absent from the observed HTML response.",
                "remediation": guidance,
                "confidence": "configuration observation",
            })
    return findings


def scan(url):
    host, port, asset = target(url)
    conn = http.client.HTTPConnection(host, port, timeout=5)
    try:
        conn.request("GET", "/", headers={"User-Agent": "Vulqora-local-header-check/0.1",
                                          "Accept": "text/html", "Connection": "close"})
        response = conn.getresponse()
        status = response.status
        headers = response.getheaders()
        if status != 200 or not any(k.lower() == "content-type" and "text/html" in v.lower() for k,v in headers):
            raise ValueError("No successful HTML assessment: expected HTTP 200 with text/html; redirects are not followed")
        findings = inspect_headers(headers, asset)
    finally:
        conn.close()
    return {
        "schema_version": 1,
        "name": "Local HTTP header assessment",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "scope": asset,
        "coverage": "local-http-root-headers-v1",
        "complete": True,
        "findings": findings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="HTTP loopback origin, explicitly authorised")
    parser.add_argument("--output", required=True, type=Path, help="Write a Vulqora JSON report")
    args = parser.parse_args()
    try:
        report = scan(args.url)
        with args.output.open("x", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            f.write("\n")
    except (ValueError, OSError, http.client.HTTPException) as e:
        parser.exit(1, f"Assessment failed: {e}\n")
    print(f"Saved {len(report['findings'])} configuration observations to {args.output}")


if __name__ == "__main__":
    main()
