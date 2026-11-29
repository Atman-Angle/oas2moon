"""Exercise the Amap example's generated SDK against a strict loopback server."""

import json
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "amap-weather"
CITY = "110101"
KEY = "mock +&? key"
LIVE = {
    "province": "Beijing", "city": "Dongcheng", "adcode": CITY,
    "weather": "Sunny", "temperature": "22", "winddirection": "North",
    "windpower": "3", "humidity": "40", "reporttime": "2026-11-29 12:00:00",
}
FORECAST = {
    "city": "Dongcheng",
    "casts": [
        {"date": "2026-11-30", "dayweather": "Cloudy", "nightweather": "Rain"}
    ],
}


def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command, cwd=cwd, encoding="utf-8", capture_output=True, timeout=180
    )


@pytest.fixture(scope="module")
def amap_sdk(tmp_path_factory: pytest.TempPathFactory) -> Path:
    sdk = tmp_path_factory.mktemp("amap") / "sdk"
    result = run([
        sys.executable, str(ROOT / "oas2moon.py"), "generate",
        str(EXAMPLE / "openapi.json"), "--module", "oas2moon/amap_weather_example",
        "--out", str(sdk),
    ], ROOT)
    assert result.returncode == 0, result.stdout + result.stderr
    shutil.copytree(EXAMPLE / "integration", sdk / "integration")
    for command in (
        ["moon", "fmt", "--check"],
        ["moon", "check", "--target", "native", "--deny-warn"],
    ):
        result = run(command, sdk)
        assert result.returncode == 0, result.stdout + result.stderr
    return sdk


@pytest.mark.parametrize("invalid_response", [False, True], ids=["success", "no-daily-forecast"])
def test_amap_generated_client_against_local_strict_service(
    amap_sdk: Path, invalid_response: bool
) -> None:
    requests: list[str] = []
    violations: list[str] = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            pass

        def do_GET(self) -> None:
            parsed = urlsplit(self.path)
            query = parse_qs(parsed.query, keep_blank_values=True)
            extensions = query.get("extensions", [""])[0]
            requests.append(extensions)
            expected = {
                "city": [CITY], "extensions": [extensions],
                "output": ["JSON"], "key": [KEY],
            }
            if (
                parsed.path != "/v3/weather/weatherInfo"
                or extensions not in {"base", "all"}
                or query != expected
                or self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}"
                or self.headers.get("Authorization") is not None
                or self.headers.get("Transfer-Encoding") is not None
                or self.headers.get("Content-Length", "0") != "0"
            ):
                violations.append(f"unexpected GET {self.path} with {self.headers}")
                self.send_error(400)
                return
            payload = {"status": "1", "info": "OK", "infocode": "10000"}
            if extensions == "base":
                payload["lives"] = [LIVE]
            else:
                forecast = {**FORECAST, "casts": []} if invalid_response else FORECAST
                payload["forecasts"] = [forecast]
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = run([
                "moon", "run", "integration", "--target", "native", "--",
                KEY, CITY, f"http://127.0.0.1:{server.server_port}",
            ], amap_sdk)
        finally:
            server.shutdown()
            thread.join()

    assert not violations, violations
    assert requests == ["base", "all"]
    if invalid_response:
        assert result.returncode != 0
        assert "expected a forecast city and at least one daily forecast" in result.stderr
    else:
        assert result.returncode == 0, result.stdout + result.stderr
        assert "Amap API status: 1" in result.stdout
        assert "City: Dongcheng, weather: Sunny, temperature: 22" in result.stdout
        assert "Forecast: Dongcheng, 2026-11-30, Cloudy/Rain" in result.stdout
