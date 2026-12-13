#!/usr/bin/env python3
"""Stand-ins for api.github.com, patchwork.kernel.org and smtp.gmail.com, fed with the recorded cases.

usage: fake_world.py <cases.json> <state dir> <scenario>
  scenario at-mail                each patch in the state reconstructed for the time its mail was sent
  scenario patch-error            the same, but patchwork answers 502 for the patches of pull request 2935
  scenario series-error           at-mail, but patchwork answers 502 for the series of pull request 2926 during the cleanup
  scenario series-error-then-ok   the same in the first round of the two steps, and no error in the second round
  scenario series-error-lasting   the same in both steps
  scenario series-gone            at-mail, but the series of pull request 2926 and its patches answer 404 and are in no list
  scenario none-new               only the pull requests whose series has no new patch: patchwork has no new patch at all
  scenario none-new-young         the same, and those pull requests are one day old
  scenario malformed-empty-young  at-mail, but every pull request is one day old and the list of new patches is answered
                                  with 200 and the body {}
  scenario valid-empty-young      the same, but the body is [] : a well-formed answer that is wrong, the patches are new

Every pull request starts open, as old as it was when its mail was sent (one day old in the -young scenarios). What the bot does to this world is appended
to <state dir>/events.jsonl, with the workflow step read from <state dir>/step. A request the bot is not known to make
is answered with 404 and recorded as "unexpected".
"""
import copy
import json
import re
import ssl
import sys
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from socketserver import StreamRequestHandler, ThreadingTCPServer
from urllib.parse import parse_qs, urlsplit

CERT, KEY = "/certs/world.crt", "/certs/world.key"
data = json.load(open(sys.argv[1]))
state_dir = Path(sys.argv[2])
scenario = sys.argv[3]
lock = threading.Lock()
API = "https://api.github.com"
REPO = "/repos/bluez/bluez"


def event(kind, **kw):
    step = (state_dir / "step").read_text().strip() if (state_dir / "step").exists() else "?"
    with lock, open(state_dir / "events.jsonl", "a") as f:
        f.write(json.dumps({"round": this_round(), "step": step, "kind": kind, **kw}) + "\n")


def this_round():
    return int((state_dir / "round").read_text()) if (state_dir / "round").exists() else 1


# the world at the moment the bot runs
now = datetime.now(timezone.utc)
prs, branches, series, patches = {}, {}, {}, {}
gone = set()        # series ids that patchwork does not have any more
for case in data["cases"]:
    if scenario in ("none-new", "none-new-young") and any(p["state_at_mail"] == "new" and not p["archived"] for p in case["patches"]):
        continue
    pr = copy.deepcopy(case["pr"])
    age = datetime.fromisoformat(case["mailed"]) - datetime.fromisoformat(pr["created_at"].replace("Z", "+00:00"))
    if scenario.endswith("-young"):
        age = timedelta(days=1)
    if scenario == "series-gone" and pr["number"] == 2926:
        gone.add(case["series"]["id"])
    pr.update(state="open", closed_at=None, created_at=(now - age).strftime("%Y-%m-%dT%H:%M:%SZ"))
    prs[pr["number"]] = pr
    branches[pr["head"]["ref"]] = pr["number"]
    series[case["series"]["id"]] = case["series"]
    for p in case["patches"]:
        p = copy.deepcopy(p)
        p["state"] = p.pop("state_at_mail")
        p["_pr"] = pr["number"]
        p["_gone"] = case["series"]["id"] in gone
        patches[p["id"]] = p


class Web(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def reply(self, obj, code=200, headers=()):
        body = b"" if code == 204 else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def unexpected(self):
        event("unexpected", request=f"{self.command} {self.headers.get('Host')}{self.path}")
        self.reply({"message": "Not Found"}, 404)

    def page(self, items, query):
        """GitHub's pagination, with its Link header: closing entries must not make the bot skip others."""
        size = int(query.get("per_page", ["30"])[0])
        n = int(query.get("page", ["1"])[0])
        last = max(1, -(-len(items) // size))
        links = []
        base = f"{API}{urlsplit(self.path).path}?per_page={size}&page="
        if n < last:
            links = [f'<{base}{n + 1}>; rel="next"', f'<{base}{last}>; rel="last"']
        self.reply(items[(n - 1) * size:n * size], headers=[("Link", ", ".join(links))] if links else [])

    def handle_any(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        url = urlsplit(self.path)
        query = parse_qs(url.query)
        host = self.headers.get("Host", "").split(":")[0]
        if host == "api.github.com":
            return self.github(url.path, query, body)
        if host == "patchwork.kernel.org":
            return self.patchwork(url.path, query)
        return self.unexpected()

    do_GET = do_POST = do_PATCH = do_DELETE = do_PUT = handle_any

    def github(self, path, query, body):
        if self.command == "GET" and path == REPO:
            return self.reply(next(iter(prs.values()))["base"]["repo"])
        if self.command == "GET" and path == f"{REPO}/pulls":
            return self.page(sorted((p for p in prs.values() if p["state"] == "open"),
                                    key=lambda p: -p["number"]), query)
        m = re.fullmatch(rf"{REPO}/pulls/(\d+)", path)
        if m and int(m[1]) in prs:
            pr = prs[int(m[1])]
            if self.command == "GET":
                return self.reply(pr)
            if self.command == "PATCH" and json.loads(body) == {"state": "closed"}:
                pr["state"] = "closed"
                event("closed", pr=pr["number"])
                return self.reply(pr)
        m = re.fullmatch(rf"{REPO}/git/refs?/heads/(\S+)", path)
        if m and m[1] in branches:
            if self.command == "GET":
                return self.reply({"ref": f"refs/heads/{m[1]}", "url": f"{API}{REPO}/git/refs/heads/{m[1]}",
                                   "object": {"type": "commit", "sha": "0" * 40, "url": API}})
            if self.command == "DELETE":
                event("branch deleted", pr=branches.pop(m[1]))
                return self.reply(None, 204)
        if self.command == "GET" and path == "/search/issues":
            sid = re.search(r'PW_SID:(\d+)', query["q"][0])[1]
            hits = [{"number": p["number"], "title": p["title"], "state": p["state"],
                     "url": f"{API}{REPO}/issues/{p['number']}"} for p in prs.values() if f"[PW_SID:{sid}]" in p["title"]]
            return self.reply({"total_count": len(hits), "incomplete_results": False, "items": hits})
        return self.unexpected()

    def patchwork(self, path, query):
        if self.command != "GET":
            return self.unexpected()
        if path == "/api/projects/":
            return self.reply(data["projects"])
        m = re.fullmatch(r"/api/series/(\d+)/", path)
        if m and int(m[1]) in series:
            step = (state_dir / "step").read_text().strip()
            if int(m[1]) in gone:
                event("patchwork 404", pr=2926)
                return self.reply({"detail": "Not found."}, 404)
            failing = (scenario == "series-error-lasting"
                       or scenario == "series-error" and step == "cleanup"
                       or scenario == "series-error-then-ok" and step == "cleanup" and this_round() == 1)
            if failing and f"[PW_SID:{m[1]}]" in prs[2926]["title"]:
                event("patchwork 502", pr=2926)
                return self.reply({"detail": "Bad Gateway"}, 502)
            return self.reply(series[int(m[1])])
        m = re.fullmatch(r"/api/patches/(\d+)/", path)
        if m and int(m[1]) in patches:
            p = patches[int(m[1])]
            if p["_gone"]:
                event("patchwork 404", pr=p["_pr"])
                return self.reply({"detail": "Not found."}, 404)
            if p["_pr"] == 2935 and scenario == "patch-error":
                event("patchwork 502", pr=2935)
                return self.reply({"detail": "Bad Gateway"}, 502)
            return self.reply(p)
        if path == "/api/patches/" and query.get("state") == ["1"] and query.get("archived") == ["false"]:
            if scenario == "malformed-empty-young":
                event("patchwork malformed list")
                return self.reply({})
            if scenario == "valid-empty-young":
                event("patchwork wrong empty list")
                return self.reply([])
            return self.reply([p for p in patches.values()
                               if p["state"] == "new" and not p["archived"] and not p["_gone"]])
        return self.unexpected()


class Smtp(StreamRequestHandler):
    """Just enough of a submission server: EHLO, STARTTLS, AUTH, one message at a time."""

    def say(self, line):
        self.wfile.write(line.encode() + b"\r\n")
        self.wfile.flush()

    def handle(self):
        secure, rcpt = False, []
        self.say("220 fake ESMTP")
        while True:
            line = self.rfile.readline().decode("utf-8", "replace").rstrip("\r\n")
            verb = line.upper().split(" ")[0]
            if not line or verb == "QUIT":
                return self.say("221 bye") if line else None
            if verb == "EHLO":
                self.say("250-fake")
                self.say("250 AUTH PLAIN" if secure else "250 STARTTLS")
            elif verb == "STARTTLS":
                self.say("220 go")
                ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                ctx.load_cert_chain(CERT, KEY)
                self.connection = ctx.wrap_socket(self.connection, server_side=True)
                self.rfile, self.wfile = self.connection.makefile("rb"), self.connection.makefile("wb")
                secure = True
            elif verb == "AUTH" and secure:
                self.say("235 ok")
            elif verb == "MAIL":
                rcpt = []
                self.say("250 ok")
            elif verb == "RCPT":
                rcpt.append(re.search(r"<(.*)>", line)[1])
                self.say("250 ok")
            elif verb == "DATA":
                self.say("354 go")
                lines = []
                while (x := self.rfile.readline()) not in (b".\r\n", b""):
                    lines.append(x[1:] if x.startswith(b"..") else x)
                event("mail", to=rcpt, raw=b"".join(lines).decode("utf-8", "replace"))
                self.say("250 queued")
            else:
                event("unexpected", request=f"SMTP {line[:40]}")
                self.say("502 no")


ThreadingTCPServer.allow_reuse_address = True
smtp = ThreadingTCPServer(("127.0.0.1", 587), Smtp)
smtp.daemon_threads = True
threading.Thread(target=smtp.serve_forever, daemon=True).start()
web = ThreadingHTTPServer(("127.0.0.1", 443), Web)
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(CERT, KEY)
web.socket = ctx.wrap_socket(web.socket, server_side=True)
(state_dir / "ready").write_text("ready\n")
web.serve_forever()
