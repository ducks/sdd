#!/usr/bin/env python3
"""Independent HTTP acceptance checks for reviewed Django CRUD apps in disposable copies."""

import argparse
from datetime import datetime, timezone
import html
from http.cookiejar import CookieJar
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import tomllib
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor, HTTPRedirectHandler, Request

CHECKS = ("startup", "authentication", "crud", "validation", "ownership", "csrf", "search", "restart", "migration", "cleanup")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Browser:
    def __init__(self, base):
        self.base = base
        self.cookies = CookieJar()
        self.opener = build_opener(HTTPCookieProcessor(self.cookies), NoRedirect())

    def request(self, path, data=None, csrf=True):
        if data is not None:
            data = dict(data)
            if csrf:
                token = next((c.value for c in self.cookies if c.name == "csrftoken"), None)
                if token:
                    data["csrfmiddlewaretoken"] = token
            data = urlencode(data).encode()
        request = Request(self.base + path, data=data)
        try:
            response = self.opener.open(request, timeout=5)
        except HTTPError as exc:
            response = exc
        with response:
            return response.status, response.read().decode(), response.headers

    def login(self, username, password):
        assert self.request("/login/")[0] == 200
        status, _, headers = self.request("/login/", {"username": username, "password": password})
        assert status == 302 and headers["Location"] == "/", "login failed"


class Verification:
    def __init__(self, project, output, allow_exec=False):
        self.source = Path(project).resolve()
        self.output = Path(output).resolve()
        if self.output == self.source or self.source in self.output.parents:
            raise ValueError("write the report outside the evaluated project")
        self.allow_exec = allow_exec
        self.rows = {name: {"status": "UNKNOWN", "detail": "Not reached"} for name in CHECKS}
        self.server = None
        self.log = None

    def result(self, name, status, detail):
        self.rows[name] = {"status": status, "detail": str(detail)}
        print(f"{status}: {name}: {detail}", flush=True)

    def command(self, *args):
        result = subprocess.run([sys.executable, "manage.py", *args], cwd=self.project,
                                env=self.env, text=True, capture_output=True, timeout=30)
        assert result.returncode == 0, result.stderr[-2000:] or result.stdout[-2000:]
        return result.stdout

    def start(self):
        self.server = subprocess.Popen([sys.executable, "manage.py", "runserver", f"127.0.0.1:{self.port}", "--noreload"],
                                       cwd=self.project, env=self.env, stdout=self.log, stderr=self.log)
        deadline = time.monotonic() + 12
        while time.monotonic() < deadline:
            assert self.server.poll() is None, "server exited; check Django configuration"
            try:
                if Browser(self.base).request("/login/")[0] == 200:
                    return
            except (URLError, TimeoutError, ConnectionError):
                pass
            time.sleep(.1)
        raise AssertionError("server did not become ready")

    def stop(self):
        if self.server is not None:
            self.server.terminate()
            try:
                self.server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.server.kill()
                self.server.wait(timeout=5)
            self.server = None

    def rows_in_db(self):
        with sqlite3.connect(self.project / "app.sqlite") as database:
            database.row_factory = sqlite3.Row
            return [dict(row) for row in database.execute("SELECT * FROM records_record ORDER BY id")]

    def new(self, browser, payload):
        status, _, headers = browser.request("/new/", payload)
        assert status == 302, f"create returned {status}"
        assert re.fullmatch(r"/records/\d+/", headers["Location"]), "missing detail redirect"
        return headers["Location"]

    def startup(self):
        self.command("check")
        self.command("makemigrations", "--check", "--dry-run")
        self.command("migrate", "--noinput")
        self.password = secrets.token_urlsafe(20)
        self.command("shell", "-c", "from django.contrib.auth import get_user_model; U=get_user_model(); "
                     f"U.objects.create_user('alice', password={self.password!r}); U.objects.create_user('bob', password={self.password!r})")
        self.start()
        self.alice, self.bob = Browser(self.base), Browser(self.base)
        self.alice.login("alice", self.password)
        self.bob.login("bob", self.password)
        return "Migrations match models; real loopback HTTP server and two accounts ready"

    def authentication(self):
        anonymous = Browser(self.base)
        for path in ("/", "/new/", "/records/1/", "/records/1/edit/", "/records/1/delete/"):
            status, _, headers = anonymous.request(path)
            assert status == 302 and headers["Location"].startswith("/login/"), f"anonymous access to {path}"
        anonymous.request("/login/")
        assert anonymous.request("/new/", self.payload)[0] == 302
        assert not self.rows_in_db(), "anonymous submission created a record"
        assert anonymous.request("/login/", {"username": "alice", "password": "wrong"})[0] == 200
        assert anonymous.request("/")[0] == 302, "wrong password authenticated"
        return "Anonymous reads/writes redirected; wrong password rejected"

    def crud(self):
        self.location = self.new(self.alice, dict(self.payload, owner=2))
        status, body, _ = self.alice.request(self.location)
        assert status == 200 and html.escape(self.payload[self.title]) in body
        records = self.rows_in_db()
        assert len(records) == 1 and records[0]["owner_id"] == 1, "client selected the owner"
        updated = dict(self.payload)
        updated[self.title] = self.updated_title
        assert self.alice.request(self.location + "edit/", updated)[0] == 302
        assert self.rows_in_db()[0][self.title] == self.updated_title
        assert html.escape(self.updated_title) in self.alice.request(self.location)[1]
        doomed = self.new(self.alice, self.payload)
        assert self.alice.request(doomed + "delete/")[0] == 200
        assert len(self.rows_in_db()) == 2, "GET deleted data"
        assert self.alice.request(doomed + "delete/", {})[0] == 302
        assert self.alice.request(doomed)[0] == 404 and len(self.rows_in_db()) == 1
        return "HTTP create/read/update/delete; escaped display, immutable owner, GET cannot delete"

    def validation(self):
        invalid = []
        for field in self.fields:
            name, kind = field["name"], field["type"]
            if field.get("required", True):
                invalid.append((name, ""))
            if kind in ("text", "long_text"):
                invalid.append((name, "x" * (field.get("max_length", 200 if kind == "text" else 4000) + 1)))
            elif kind == "choice":
                invalid.append((name, "__not_a_choice__"))
            elif kind == "integer":
                invalid.append((name, "not-an-integer"))
                if "min" in field:
                    invalid.append((name, str(field["min"] - 1)))
                if "max" in field:
                    invalid.append((name, str(field["max"] + 1)))
            elif kind == "date":
                invalid.append((name, "2026-02-30"))
        before = self.rows_in_db()
        for name, value in invalid:
            payload = dict(self.payload)
            payload[name] = value
            for path in ("/new/", self.location + "edit/"):
                status, body, _ = self.alice.request(path, payload)
                assert status == 200 and "errorlist" in body, f"accepted invalid {name} at {path}"
                assert self.rows_in_db() == before, f"invalid {name} changed stored data"
        return f"Rejected {len(invalid)} invalid field values on both create and edit"

    def ownership(self):
        before = self.rows_in_db()
        assert html.escape(self.updated_title) not in self.bob.request("/")[1], "list leaked another user's record"
        assert html.escape(self.updated_title) not in self.bob.request("/?q=" + self.search_term)[1]
        for suffix in ("", "edit/", "delete/"):
            assert self.bob.request(self.location + suffix)[0] == 404, f"cross-user read {suffix}"
        for suffix, payload in (("edit/", self.payload), ("delete/", {})):
            assert self.bob.request(self.location + suffix, payload)[0] == 404, f"cross-user write {suffix}"
        assert self.rows_in_db() == before, "another user modified stored data"
        # Owner tampering on edit must also leave the record with Alice.
        update = dict(self.payload, owner=2)
        update[self.title] = self.updated_title
        assert self.alice.request(self.location + "edit/", update)[0] == 302
        assert self.rows_in_db() == before
        return "Other account cannot list, search, read, edit or delete Alice's record; owner injection ignored"

    def csrf(self):
        before = self.rows_in_db()
        for path, payload in (("/new/", self.payload), (self.location + "edit/", self.payload), (self.location + "delete/", {}), ("/logout/", {})):
            assert self.alice.request(path, payload, csrf=False)[0] == 403, f"CSRF missing on {path}"
        assert self.rows_in_db() == before
        assert self.alice.request("/logout/")[0] == 405
        assert self.alice.request("/logout/", {})[0] == 302
        assert self.alice.request("/")[0] == 302, "logout did not end session"
        self.alice.login("alice", self.password)
        return "Mutation and logout require CSRF token; logout ends session"

    def search(self):
        assert html.escape(self.updated_title) in self.alice.request("/?q=" + self.search_term)[1]
        assert html.escape(self.updated_title) not in self.alice.request("/?q=zzzznomatchzzzz")[1]
        for _ in range(26):
            self.new(self.alice, self.payload)
        first = self.alice.request("/")[1]
        second = self.alice.request("/?page=2")[1]
        assert len(re.findall(r'href="/records/\d+/"', first)) == 25
        assert len(re.findall(r'href="/records/\d+/"', second)) == 2
        assert self.alice.request("/?page=invalid")[0] == 200
        return "Search filters records; 27 records paginate as 25 + 2"

    def restart(self):
        before = self.rows_in_db()
        self.stop()
        self.start()
        assert self.rows_in_db() == before
        status, body, _ = self.alice.request(self.location)
        assert status == 200 and html.escape(self.updated_title) in body, "record/session lost across restart"
        return "Records and authenticated session survived full server process restart"

    def migration(self):
        before = self.rows_in_db()
        self.stop()
        path = self.project / "records/models.py"
        path.write_text(path.read_text() + '\n    acceptance_note = models.CharField(max_length=80, null=True, blank=True)\n')
        self.command("makemigrations", "records", "--noinput")
        self.command("migrate", "--noinput")
        after = self.rows_in_db()
        assert len(before) == len(after)
        for old, new in zip(before, after):
            assert new.pop("acceptance_note") is None
            assert old == new, "migration changed existing data or ownership"
        self.start()
        assert self.alice.request(self.location)[0] == 200
        return "Native additive migration preserved all existing records and ownership"

    def run(self):
        if not self.allow_exec:
            for name in CHECKS:
                self.result(name, "SKIP", "Audit only; execution requires --allow-exec after review")
        else:
            with tempfile.TemporaryDirectory(prefix="sdd-crud-verify-") as temporary:
                try:
                    self.project = Path(temporary) / "app"
                    shutil.copytree(self.source, self.project, ignore=shutil.ignore_patterns(".git", ".venv", ".env", ".secret-key", "__pycache__", "*.pyc", "*.sqlite", "*.sqlite-*"))
                    spec = tomllib.loads((self.project / "app.toml").read_text())
                    self.fields = spec["fields"]
                    self.title = self.fields[0]["name"]
                    self.payload = {}
                    for field in self.fields:
                        kind = field["type"]
                        value = {"text": "Example", "long_text": "A useful note", "date": "2026-11-27"}.get(kind)
                        if kind in ("text", "long_text"):
                            value = value[:field.get("max_length", 200 if kind == "text" else 4000)]
                        if kind == "integer":
                            value = str(max(field.get("min", -2147483647), min(3, field.get("max", 2147483647))))
                        if kind == "choice":
                            value = field["choices"][0]
                        self.payload[field["name"]] = value
                    self.updated_title = 'Revised <script>alert("x")</script>'[:self.fields[0].get("max_length", 200)]
                    self.search_term = self.updated_title.split(" ")[0]
                    self.env = {key: value for key, value in os.environ.items() if key in ("PATH", "PYTHONPATH", "PYTHONHOME", "LANG", "TZ")}
                    self.env["APP_SECRET_KEY"] = secrets.token_urlsafe(48)
                    with socket.socket() as sock:
                        sock.bind(("127.0.0.1", 0))
                        self.port = sock.getsockname()[1]
                    self.base = f"http://127.0.0.1:{self.port}"
                    self.log = (Path(temporary) / "server.log").open("w+")
                    for name in CHECKS[:-1]:
                        try:
                            self.result(name, "PASS", getattr(self, name)())
                        except Exception as exc:
                            self.result(name, "FAIL", str(exc) or type(exc).__name__)
                            if name == "startup":
                                break
                except Exception as exc:
                    self.result("startup", "FAIL", str(exc))
                finally:
                    try:
                        self.stop()
                        if self.log:
                            self.log.close()
                        self.result("cleanup", "PASS", "Owned server stopped; disposable directory removed on exit")
                    except Exception as exc:
                        self.result("cleanup", "FAIL", str(exc))
        report = {"project": str(self.source), "timestamp": datetime.now(timezone.utc).isoformat(), "checks": self.rows}
        self.output.parent.mkdir(parents=True, exist_ok=True)
        self.output.write_text(json.dumps(report, indent=2) + "\n")
        return 0 if all(row["status"] == "PASS" for row in self.rows.values()) else (1 if self.allow_exec else 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--allow-exec", action="store_true")
    args = parser.parse_args()
    try:
        return Verification(args.project, args.output, args.allow_exec).run()
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
