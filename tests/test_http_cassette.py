from sec_http_cassette import Cassette
from sec_http_cassette.cli import main


def test_record_scrubs_and_replays(tmp_path):
    cassette = Cassette()
    cassette.record(
        "POST",
        "https://api.test/items",
        request_headers={"Authorization": "Bearer abc", "X-Trace": "sk-1234567890abcdefghij"},
        request_body=b'{"ok":true}',
        status=201,
        response_headers={"Set-Cookie": "session=secret"},
        response_body=b"created",
    )
    saved = tmp_path / "cassette.json"
    cassette.save(saved)
    text = saved.read_text()
    assert "Bearer abc" not in text
    assert "sk-1234567890abcdefghij" not in text
    loaded = Cassette.load(saved)
    response = loaded.response_for("POST", "https://api.test/items", b'{"ok":true}')
    assert response["status"] == 201
    assert response["body"] == b"created"
    assert loaded.response_for("GET", "https://api.test/items") is None


def test_cli(tmp_path, capsys):
    cassette = Cassette()
    cassette.record("GET", "https://api.test/ping", status=200, response_body=b"pong")
    path = tmp_path / "c.json"
    cassette.save(path)
    assert main(["list", str(path), "--json"]) == 0
    assert "api.test/ping" in capsys.readouterr().out
