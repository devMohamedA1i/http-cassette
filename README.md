# sec-http-cassette

Record-and-replay HTTP fixture cassettes with automatic Authorization/cookie scrubbing for deterministic offline tests.
Written in Python for application security and software supply-chain safety, it runs locally and its test suite is fully testable offline.

## Problem

HTTP tests need replayable fixtures without leaking credentials into the repo. This cassette scrubs secret headers and body patterns on record, then replays by method/URL/body hash.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Record in code and save:

```python
cassette.record("GET", "https://api.example.com/ping", status=200, response_body=b"pong")
cassette.save("cassette.json")
```

3. Inspect and replay:

```bash
sec-http-cassette list cassette.json --json
```

## Architecture

Authorization, cookie, set-cookie, and API-key headers are replaced with `[REDACTED]`; body text patterns for common key shapes are scrubbed. Replay keys hash method, URL, and exact request body.

## Usage

```python
response = cassette.response_for("GET", url)
```

CLI commands: `list CASSETTE [--json]` and `show CASSETTE INDEX`.

## License

Apache-2.0. See [LICENSE](LICENSE).
