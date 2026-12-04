"""Read-only curated feeds. Callers provide registry IDs, never URLs."""

import ipaddress
import json
import re
import socket
import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree.ElementTree import ParseError

import httpx
from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException
from pydantic import ValidationError

from .domain import ARXIV_TITLE_FEED, ARXIV_TITLE_MAX_ENTRIES, Item, SourceSnapshot
from .radar import sha

FEEDS = {
    ARXIV_TITLE_FEED: "https://rss.arxiv.org/rss/cs.AI+cs.LG+cs.CL+cs.CV+cs.MA",
    "arxiv_ai_pilot": "https://export.arxiv.org/api/query?search_query=%28cat%3Acs.AI+OR+cat%3Acs.LG+OR+cat%3Acs.CL+OR+cat%3Acs.CV+OR+cat%3Acs.MA%29&sortBy=submittedDate&sortOrder=descending&max_results=40",
    "arxiv_cs_dc": "https://rss.arxiv.org/rss/cs.DC",
    "arxiv_recent_dc": "https://export.arxiv.org/api/query?search_query=cat%3Acs.DC&sortBy=submittedDate&sortOrder=descending&max_results=2",
}
DOCS = {
    "json": (
        "https://docs.python.org/3/library/json.html",
        "JSON is not a framed protocol",
        "fails",
        "line_delimited_records",
    ),
    "jsonl": (
        "https://jsonlines.org/",
        "Each Line is a Valid JSON Value",
        "meets",
        "line_delimited_records",
    ),
    "sqlite": (
        "https://www.sqlite.org/lang_transaction.html",
        "only one simultaneous write transaction",
        "fails",
        "independent_row_writes",
    ),
    "postgresql": (
        "https://www.postgresql.org/docs/current/explicit-locking.html",
        "they block only writers and lockers to the same row",
        "meets",
        "independent_row_writes",
    ),
}
MAX_BYTES = 1_048_576
ARXIV_TITLE_MAX_BYTES = 4 * MAX_BYTES
ARTICLE = re.compile(r"https://arxiv\.org/abs/(\d{4}\.\d{4,5})(?:v\d+)?\Z")


class SourceFailure(ValueError):
    def __init__(self, reason, retry_after_seconds=None):
        super().__init__(reason)
        self.retry_after_seconds = retry_after_seconds


def retry_delay(value, now):
    if not value or len(value) > 128:
        return None
    try:
        seconds = (
            int(value)
            if value.isascii() and value.isdecimal()
            else (parsedate_to_datetime(value).astimezone(UTC) - now).total_seconds()
        )
    except (ValueError, OverflowError, TypeError):
        return None
    # Round dates up. The bounded integer also keeps persisted timestamps safe.
    return min(2147483647, max(0, -int(-seconds // 1)))


def addresses(host):
    candidates = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    return [row[4][0] for row in candidates]


def read_public_feed(source, approved, timeout, *, resolve=addresses, transport=None):
    if source not in approved or source not in FEEDS:
        raise SourceFailure("scope_denied")
    return _read_public(FEEDS[source], timeout, resolve=resolve, transport=transport)


def _read_public(approved_url, timeout, *, resolve=addresses, transport=None):
    max_bytes = (
        ARXIV_TITLE_MAX_BYTES if approved_url == FEEDS[ARXIV_TITLE_FEED] else MAX_BYTES
    )
    url = urlsplit(approved_url)
    if url.scheme != "https" or url.hostname not in {
        "rss.arxiv.org",
        "export.arxiv.org",
        "www.sqlite.org",
        "www.postgresql.org",
        "api.github.com",
        "docs.python.org",
        "jsonlines.org",
    }:
        raise SourceFailure("scope_denied")
    start = time.monotonic()
    ips = [ipaddress.ip_address(raw) for raw in resolve(url.hostname)]
    if not ips or any(
        not ip.is_global or ip.is_multicast or ip.is_reserved for ip in ips
    ):
        raise SourceFailure("destination_denied")
    # Pin the connection to the checked address; preserve TLS hostname verification and Host.
    ip = next((address for address in ips if address.version == 4), ips[0])
    target = httpx.URL(approved_url).copy_with(host=str(ip))
    remaining = timeout - (time.monotonic() - start)
    if remaining <= 0:
        raise SourceFailure("timeout")
    with (
        httpx.Client(
            transport=transport,
            trust_env=False,
            follow_redirects=False,
            timeout=min(10, remaining),
        ) as client,
        client.stream(
            "GET",
            target,
            headers={
                "Host": url.hostname,
                "Accept-Encoding": "identity",
                "User-Agent": "ALTER-ResearchRadar/0.1 (local research reader)",
            },
            extensions={"sni_hostname": url.hostname},
        ) as response,
    ):
        if response.status_code != 200:
            delay = retry_delay(response.headers.get("Retry-After"), datetime.now(UTC))
            raise SourceFailure(f"http_{response.status_code}", delay)
        if response.headers.get("content-encoding", "identity").lower() != "identity":
            raise SourceFailure("unexpected_encoding")
        data = bytearray()
        for chunk in response.iter_raw(chunk_size=16384):
            if len(data) + len(chunk) > max_bytes:
                raise SourceFailure("oversized_response")
            if time.monotonic() - start >= timeout:
                raise SourceFailure("timeout")
            data.extend(chunk)
        return bytes(data)


def parse_feed(data: bytes, *, research_brief=False, rss_only=False) -> list[Item]:
    if len(data) > (ARXIV_TITLE_MAX_BYTES if rss_only else MAX_BYTES):
        raise SourceFailure("oversized_response")
    root = ElementTree.fromstring(data, forbid_dtd=True)
    atom = "{http://www.w3.org/2005/Atom}"
    if research_brief and root.tag != atom + "feed":
        raise SourceFailure("invalid_feed")
    if rss_only and root.tag != "rss":
        raise SourceFailure("invalid_feed")
    if root.tag == atom + "feed":
        if not root.findtext(atom + "title"):
            raise SourceFailure("invalid_feed")
        items = []
        for entry in root.findall(atom + "entry"):
            link = (entry.findtext(atom + "id") or "").replace(
                "http://arxiv.org/", "https://arxiv.org/", 1
            )
            match = ARTICLE.fullmatch(link)
            if not match:
                raise SourceFailure("invalid_item")
            title = " ".join((entry.findtext(atom + "title") or "").split())
            metadata = {}
            if research_brief:
                abstract = " ".join((entry.findtext(atom + "summary") or "").split())
                if not abstract:
                    raise SourceFailure("missing_abstract")
                metadata = {
                    "abstract": abstract,
                    "authors": [
                        n.text.strip()
                        for n in entry.findall(atom + "author/" + atom + "name")
                        if n.text
                    ],
                    "published": entry.findtext(atom + "published"),
                }
            items.append(
                Item(
                    id="paper_" + sha(match[1].encode())[:24],
                    source_uri=link,
                    excerpt=title,
                    **metadata,
                )
            )
        return items
    channel = root.find("channel")
    if root.tag != "rss" or channel is None or not channel.findtext("title"):
        raise SourceFailure("invalid_feed")
    entries = channel.findall("item")
    if len(entries) > (ARXIV_TITLE_MAX_ENTRIES if rss_only else 500):
        raise SourceFailure("too_many_items")
    items = []
    for entry in entries:
        link = (entry.findtext("link") or "").strip()
        match = ARTICLE.fullmatch(link)
        title = (entry.findtext("title") or "").strip()
        if not match or not title or len(title) > 4096:
            raise SourceFailure("invalid_item")
        items.append(
            Item(
                id="paper_" + sha(match[1].encode())[:24],
                source_uri=link,
                excerpt=title,
            )
        )
    return items


def acquire(source, approved, timeout, *, fetch=read_public_feed) -> SourceSnapshot:
    observed = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        if source not in FEEDS or source not in approved:
            raise SourceFailure("scope_denied")
        items = parse_feed(
            fetch(source, approved, timeout),
            research_brief=source == "arxiv_ai_pilot",
            rss_only=source == ARXIV_TITLE_FEED,
        )
        return SourceSnapshot(
            source=source, observed_at=observed, status="ok", items=items
        )
    except (
        SourceFailure,
        httpx.HTTPError,
        OSError,
        ParseError,
        DefusedXmlException,
        ValidationError,
    ) as exc:
        reason = failure_reason(exc)
        return SourceSnapshot(
            source=source,
            observed_at=observed,
            status="unavailable",
            items=[],
            failure_reason=reason,
            retry_after_seconds=getattr(exc, "retry_after_seconds", None),
        )


def failure_reason(exc):
    if isinstance(exc, SourceFailure):
        return str(exc)
    return "timeout" if isinstance(exc, httpx.TimeoutException) else "retrieval_failed"


class PageText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def acquire_workflow(contract, source, timeout, *, read=_read_public, authorize=None):
    observed = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    deadline = time.monotonic() + timeout

    def get(url):
        if authorize is not None and not authorize():
            raise SourceFailure("scope_denied")
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise SourceFailure("timeout")
        return read(url, remaining)

    try:
        if source not in contract.source_policy.required_sources:
            raise SourceFailure("scope_denied")
        if contract.mission and source in DOCS:
            url, phrase, assessment, criterion = DOCS[source]
            page = PageText()
            page.feed(get(url).decode("utf-8"))
            if phrase not in " ".join(" ".join(page.parts).split()):
                raise SourceFailure("expected_passage_missing")
            items = [
                Item(
                    id="locking"
                    if criterion == "independent_row_writes"
                    else "framing",
                    excerpt=phrase,
                    source_uri=url,
                    option=source,
                    criterion=criterion,
                    assessment=assessment,
                )
            ]
        elif contract.repository and source == "github":
            items = repository_items(contract.repository, get)
        else:
            raise SourceFailure("scope_denied")
        return SourceSnapshot(
            source=source, observed_at=observed, status="ok", items=items
        )
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        OSError,
        httpx.HTTPError,
    ) as exc:
        reason = failure_reason(exc)
        return SourceSnapshot(
            source=source,
            observed_at=observed,
            status="unavailable",
            items=[],
            failure_reason=reason,
            retry_after_seconds=getattr(exc, "retry_after_seconds", None),
        )


def repository_items(repository, get):
    slug = repository.slug
    base = "https://api.github.com/repos/" + slug
    public = json.loads(get(base))
    if (
        public.get("private") is not False
        or public.get("full_name", "").lower() != slug.lower()
    ):
        raise SourceFailure("scope_denied")
    items = []
    web = "https://github.com/" + slug
    for resource in ("issues", "commits"):
        seen = 0
        size = min(20, repository.window)
        for page in range(1, (repository.window + size - 1) // size + 1):
            query = f"?per_page={size}&page={page}"
            if resource == "issues":
                query += "&state=all&sort=updated&direction=desc"
            rows = json.loads(get(base + "/" + resource + query))
            if not isinstance(rows, list):
                raise SourceFailure("invalid_response")
            for row in rows[: repository.window - seen]:
                if resource == "issues":
                    number = int(row["number"])
                    kind = "pull" if "pull_request" in row else "issues"
                    detail = f"{kind} #{number} ({row['state']}, {row['updated_at']}): {row['title']}"
                    items.append(
                        Item(
                            id=f"issue_{number}",
                            excerpt=detail,
                            source_uri=f"{web}/{kind}/{number}",
                        )
                    )
                else:
                    commit = row["sha"]
                    if not re.fullmatch("[0-9a-f]{40}", commit):
                        raise SourceFailure("invalid_commit")
                    title = row["commit"]["message"].splitlines()[0][:512]
                    items.append(
                        Item(
                            id="commit_" + commit,
                            excerpt=f"{commit} {title}",
                            source_uri=f"{web}/commit/{commit}",
                        )
                    )
                seen += 1
            if len(rows) < size or seen >= repository.window:
                break
    return items
