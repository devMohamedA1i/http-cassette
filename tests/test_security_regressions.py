from sec_http_cassette.core import Cassette


def test_scrubs_secrets_in_bodies_and_still_matches_replay():
    c = Cassette()
    secret_url = "https://api.example.com/v1?key=sk-1234567890abcdef"
    req_body = b'{"token":"AKIA1234567890ABCDEF"}'
    resp_body = b'{"auth":"Bearer supersecrettoken123"}'

    entry = c.record("POST", secret_url, request_body=req_body, response_body=resp_body)
    assert "sk-1234567890abcdef" not in entry.url
    replayed = c.response_for("POST", secret_url, body=req_body)
    assert replayed is not None
    assert b"supersecrettoken123" not in replayed["body"]
    assert b"AKIA1234567890ABCDEF" not in entry.request_body_b64.encode()
