"""Bounded local retrieval for curated and locally synchronized wiki references."""

from __future__ import annotations

import os
import re
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

_INDEX_ROW = re.compile(
    r"^\|\s*\[([^\]]{1,120})\]\(([A-Za-z0-9][A-Za-z0-9_-]{0,79}\.md)\)"
    r"\s*\|\s*(.{1,500}?)\s*\|\s*$"
)
_INDEX_SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}\.md\Z")
_REVIEW = re.compile(r"^Reviewed ([0-9]{4}-[0-9]{2}-[0-9]{2})\.$")
_BUILD = re.compile(r"^Game build:\s*([A-Za-z0-9][A-Za-z0-9._-]{0,63})\s*$")
_QUERY_WORD = re.compile(r"(?:[0-9]+(?:\.[0-9]+){1,3}|[a-zA-Z][a-zA-Z0-9-]{1,})")
_CHANNEL = r"(?:e?ptu|live)"
_CHANNEL_LABEL = re.compile(r"\b(?:(?i:e?ptu)|LIVE|(?i:live)(?=\s+(?i:servers?|build|patch)\b))\b")
_TRANSFER_CHANNEL = re.compile(
    rf"\b(?P<channel>{_CHANNEL})\b(?:\s+(?:servers?|channel|build|release|version)\b)?",
    re.I,
)
_TRANSFER_ACTION = re.compile(
    r"\b(?:transfer(?:s|red|ring)?|cop(?:y|ies|ied|ying)|carr(?:y|ies|ied|ying)[ -]+over)\b",
    re.I,
)
_TRANSFER_SUBJECT = re.compile(
    r"\b(?:a?uec|credits?|progress(?:ion)?|accounts?|saves?|characters?|ships?|equipment|rentals?|"
    r"items?|inventory|gear|currency|stuff|anything|everything)\b",
    re.I,
)
_TRANSFER_ALIASES = {
    "progression": "progress", "save": "progress", "saves": "progress", "anything": "progress",
    "everything": "progress", "character": "progress", "characters": "progress", "credit": "credits",
    "auec": "credits", "currency": "credits", "ship": "ships", "rental": "rentals", "item": "equipment",
    "items": "equipment", "inventory": "equipment", "gear": "equipment", "stuff": "equipment",
}
_TRANSFER_TO = re.compile(r"\b(?:to|into|onto)\s+(?:the\s+)?$", re.I)
_TRANSFER_FROM = re.compile(r"\b(?:from|on|in|out of)\s+(?:the\s+)?$", re.I)
_TRANSFER_END = re.compile(r"^\s*(?:$|[?!.,;]|\b(?:from|after|before|if|when|once|in alpha)\b)", re.I)
_TRANSFER_UNRELATED = re.compile(
    r"[,;!?\n]|\.(?!\d)|\b(?:compar(?:e|es|ing|ison)|differ(?:ent|ences?|s)?|between|versus|vs|but|or)\b",
    re.I,
)
_TRANSFER_POSSESSIVE = re.compile(r"^(?:['’]s)?\s+", re.I)
_COPY_ACCOUNT_AFTER = re.compile(r"^\s+(?:(?:my|our|the|an?)\s+)?(?:live\s+)?accounts?\b", re.I)
_COPY_ACCOUNT_BEFORE = re.compile(r"\baccounts?\s+(?:(?:be|get)\s+)?$", re.I)
_ALPHA_5_SHORT_NAMES = {
    "5.0.0": "5.0",
    "5.0.0-live": "5.0-live",
    "5.0.0-ptu": "5.0-ptu",
    "5.0.0-eptu": "5.0-eptu",
}
_VERSION = (
    rf"(?:(?P<before>{_CHANNEL})[ _-]+)?v?(?P<number>[0-9]+(?:\.[0-9]+){{1,3}}[a-z]?)"
    rf"(?:[ _-]+(?P<after>{_CHANNEL})(?P<revision>\.[0-9]+)?)?"
)
# A named companion release is part of the topic. It cannot select a Star
# Citizen patch. Retain the exact product and version when matching a guide.
_COMPANION_NAME = re.compile(
    r"\b(?P<product>versemfd|verseguide desktop|wingman(?: ai| navigation| controls| flight)?"
    r"|(?:wailing )?wilma|sc radio|enhanced timers|wikillm|gameglass|voice comms|setrouteai)\b", re.I,
)
_COMPANION_RELEASE = re.compile(
    _COMPANION_NAME.pattern +
    r"\s+(?:version\s+)?v?(?P<number>[0-9]+(?:\.[0-9]+){1,3}[a-z]?)"
    r"(?![\w-]|\.\w|\s+(?:e?ptu|live)\b)",
    re.I,
)
# A device version is context for a setup question, never the requested game patch.
_DEVICE_RELEASE = re.compile(
    r"\b(?:ios|ipados|android|fire ?os|safari)\s+(?:version\s+)?v?"
    r"(?P<number>[0-9]+(?:\.[0-9]+){1,3})(?!\w|\.\w|[- ](?:e?ptu|live)\b)",
    re.I,
)
_INLINE_BUILD = re.compile(
    rf"(?<![\w.-])(?:(?P<cue>patch|alpha|build|version|in|for|on|since|from|as of|with)[ -]+)?"
    rf"(?![0-9]+\.[0-9]+\s*(?:%|°|(?:km|m|scu|au|ms|s|l|g|kg|hz|fps|seconds?|minutes?|hours?)\b))"
    rf"(?P<build>{_VERSION})(?![\w-]|\.\w)",
    re.I,
)
_LINK = re.compile(r"\[[^\]]{1,200}\]\(([^)\s]{1,500})\)")
_STOP_WORDS = frozenset({
    "as", "at", "be", "can", "do", "get", "has", "if", "in", "is", "it", "like", "my", "of", "on", "to", "was", "will",
    "about", "after", "also", "and", "are", "does", "for", "from", "how", "into",
    "its", "mean", "more", "that", "the", "their", "them", "then", "there", "these",
    "this", "those", "what", "when", "where", "which", "with", "would",
})
_MAX_QUERY_BYTES = 512
_MAX_RESULTS = 3
_MAX_INDEXED_PAGES = 128
_MAX_EXCERPT_CHARS = 1600
_MAX_INDEX_BYTES = 64 * 1024
_MAX_PAGE_BYTES = 512 * 1024
_COMMUNITY_SOURCE = "https://starcitizen.tools/index.php?oldid={}"


def _eligible_public_citation(url: str) -> bool:
    try:
        parsed = urlsplit(url)
    except ValueError:
        return False
    if parsed.netloc not in {
        "starcitizen.tools", "robertsspaceindustries.com", "support.robertsspaceindustries.com",
    }:
        return False
    return parsed.scheme == "https" and not parsed.query and not parsed.fragment


_ALSO_LISTED = re.compile(r" \(also (\d+\.\d+\.\d+(?:, \d+\.\d+\.\d+){0,15})\)")


def _companion_releases(text: str, *, include_list: bool = False) -> set[tuple[str, str]]:
    releases = set()
    for match in _COMPANION_RELEASE.finditer(text):
        product = match["product"].lower().removesuffix(" ai").removeprefix("wailing ")
        releases.add((product, match["number"].lower()))
        # Only an explicit list next to this product can extend its coverage.
        # An intervening game patch or a neighbouring tool is never a match.
        if include_list and (extra := _ALSO_LISTED.match(text, match.end())):
            releases.update((product, version) for version in extra[1].split(", "))
    return releases


def match_companion_versions(query: str, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """A keyword hit like Wingman's Hangar is not evidence of a software release."""
    requested = _companion_releases(query)
    if not requested:
        return rows
    return [
        row for row in rows
        if requested.issubset(_companion_releases(
            " ".join(str(row.get(field) or "") for field in ("title", "section", "excerpt")),
            include_list=True,
        ))
        and all(feature not in query.casefold() or feature in
                " ".join(str(row.get(k) or "") for k in ("section", "excerpt", "title")).casefold()
                for feature in ("flight mix", "auto gps"))
    ]


def _query_terms(query: object) -> tuple[str, ...]:
    if type(query) is not str or not query.strip():
        return ()
    if len(query.encode("utf-8")) > _MAX_QUERY_BYTES:
        return ()
    terms = []
    for word in _QUERY_WORD.findall(query.lower()):
        if word not in _STOP_WORDS and word not in terms:
            terms.append(word)
    return tuple(terms[:24])


_SHORT_ACTION = re.compile(
    r"(?:(?:how|where)\s+)?(?:(?:do|can|could|should|would)\s+(?:i|we|you)\s+)?"
    r"(?:please\s+)?(?P<verb>turn|switch|set|start|stop|enable|disable|install|open|use|configure|"
    r"restart|pause|resume|cancel|remove|connect|disconnect|reconnect|mute|unmute)"
    r"(?:\s+(?P<before>on|off|up))?\s+(?:it|that|this|them|those)"
    r"(?:\s+(?P<after>on|off|up))?(?:\s+again)?[?.!]*", re.I,
)
_VERSION_FOLLOWUP = re.compile(
    r"(?:what|how) about (?:version )?v?([0-9]+(?:\.[0-9]+){1,3}[a-z]?)[?.!]*", re.I,
)


def resolve_follow_up(query: str, topic: str | None) -> tuple[str, str | None]:
    """Resolve only subjectless follow-ups. Never cache a player's previous topic."""
    short = " ".join(query.split())
    action = _SHORT_ACTION.fullmatch(short)
    version = _VERSION_FOLLOWUP.fullmatch(short)
    if not (action or version):
        return query, None
    if topic is None or (isinstance(topic, str) and not topic.strip()):
        raise LookupError("Ask which feature the player means.")
    if not _query_terms(topic) or not topic.isprintable():
        raise ValueError("invalid_follow_up_topic")
    topic = " ".join(topic.split())
    if version:
        # Never reinterpret a bare version as a game patch or guess between two apps.
        matches = list(_COMPANION_NAME.finditer(topic))
        if len(matches) != 1:
            raise LookupError("Ask which app or game build the player means.")
        release = _COMPANION_RELEASE.search(topic)
        end = release.end() if release else matches[0].end()
        resolved = topic[:matches[0].end()] + " " + version[1] + topic[end:]
        return resolved, resolved
    verb = action["verb"].lower()
    particle = action["before"] or action["after"] or ""
    if particle.lower() == "off" or verb == "disable":
        verb, particle = "stop", ""
    return f"{verb} {particle} {topic}".replace("  ", " "), topic


def matches_topic(row: dict, topic: str) -> bool:
    """Do not let a shared verb alone authorize a different subject."""
    text = " ".join(str(row.get(k) or "") for k in ("title", "section", "excerpt"))
    return set(_query_terms(topic)).issubset(_QUERY_WORD.findall(_LINK.sub("", text.lower())))


def _decode(path: Path, limit: int) -> str:
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if not 0 < len(raw) <= limit:
        raise ValueError("wiki file size outside bound")
    return raw.decode("utf-8", errors="strict")


def _indexed_pages(wiki_root: Path) -> tuple[tuple[str, str, str], ...]:
    index = _decode(wiki_root / "README.md", _MAX_INDEX_BYTES)
    result: list[tuple[str, str, str]] = []
    for line in index.splitlines():
        if not line.lstrip().startswith("|") or "[" not in line:
            continue
        match = _INDEX_ROW.fullmatch(line)
        if match is None:
            if re.match(r"^\|\s*\[", line):
                raise ValueError("wiki index row does not use the canonical link/summary shape")
            continue
        title, slug, summary = match.groups()
        if _INDEX_SLUG.fullmatch(slug) is None or not summary.strip():
            raise ValueError("unsupported wiki index row")
        if slug == "README.md" or any(existing_slug == slug for existing_slug, _, _ in result):
            raise ValueError("duplicate or recursive wiki index path")
        result.append((slug, title.strip(), summary.strip()))
        if len(result) > _MAX_INDEXED_PAGES:
            raise ValueError("wiki index exceeds the fixed page limit")
    if not result:
        raise ValueError("wiki index has no supported topic rows")
    return tuple(result)


def community_db_path(db_path: Path | str | None = None) -> Path:
    """Return the caller-selected or standard local wiki cache path."""
    if db_path is not None:
        return Path(db_path).expanduser()
    override = os.environ.get("SC_WIKI_DB")
    return (Path(override).expanduser() if override else
            Path.home() / ".starcitizen-wiki" / "wiki.sqlite3")


def _parse_game_page(
    slug: str, indexed_title: str, text: str, *, citation: str | None = None,
) -> tuple[dict[str, Any], ...]:
    lines = text.splitlines()
    if len(lines) < 3 or not lines[0].startswith("# ") or lines[1] != "":
        return ()
    title = lines[0][2:].strip()
    if not title or title != indexed_title or _REVIEW.fullmatch(lines[2]) is None:
        return ()
    reviewed = _REVIEW.fullmatch(lines[2]).group(1)
    try:
        date.fromisoformat(reviewed)
    except ValueError:
        return ()
    body = "\n".join(lines[3:]).strip()
    if body.startswith("Game build:"):
        first, separator, remaining = body.partition("\n\n")
        match = _BUILD.fullmatch(first)
        if match is not None:
            page_build = match.group(1)
            body = remaining if separator else ""
        else:
            page_build = None
    else:
        page_build = None

    sections: list[tuple[str, list[str]]] = []
    current_title: str | None = None
    current_lines: list[str] = []
    for line in body.splitlines():
        if line.startswith("## "):
            if current_title is not None:
                sections.append((current_title, current_lines))
            current_title = line[3:].strip()
            if current_title.casefold() == "revision history":
                break
            current_lines = []
        elif current_title is not None:
            current_lines.append(line)
    else:
        if current_title is not None:
            sections.append((current_title, current_lines))

    parsed: list[dict[str, Any]] = []
    for heading, section_lines in sections:
        content = "\n".join(section_lines).strip()
        if not content:
            continue
        section_build = page_build
        first_paragraph = content.split("\n\n", 1)[0].strip()
        build_match = _BUILD.fullmatch(first_paragraph)
        if build_match is not None:
            section_build = build_match.group(1)
            content = content[len(first_paragraph):].lstrip()
        if not content:
            continue
        # A source-only paragraph is the footnote to the preceding paragraph.
        content = re.sub(r"\n\n(?=\[Source\]\(https://)", "\n", content)
        for paragraph in content.split("\n\n"):
            # Keep the citation next to the claim it actually supports.
            links = tuple(dict.fromkeys(
                link for link in _LINK.findall(paragraph)
                if link.startswith("https://") and urlsplit(link).hostname
            ))
            if not links and not citation:
                continue
            parsed.append({
                "title": title, "heading": heading, "reviewed": reviewed,
                "game_build": section_build, "text": paragraph,
                "page_url": links[0] if links else citation, "links": links,
            })
    return tuple(parsed)


def guide_status(wiki_root: Path) -> dict[str, object]:
    """Report dates from the shipped references independently of online updates."""
    base = Path(wiki_root)
    try:
        entries = _indexed_pages(base)
    except (OSError, UnicodeError, ValueError):
        return {"status": "unavailable", "reviewed": {}, "unreadable": []}
    reviewed, unreadable = {}, []
    for slug, title, _ in entries:
        try:
            rows = _parse_game_page(slug, title, _decode(base / slug, _MAX_PAGE_BYTES))
            if rows:
                reviewed[title] = rows[0]["reviewed"]
                continue
        except (OSError, UnicodeError, ValueError):
            pass
        unreadable.append(title)
    return {"status": "partial" if unreadable else "ready",
            "reviewed": reviewed, "unreadable": unreadable}


def _build_key(value: object) -> str | None:
    if type(value) is not str or not value.strip() or len(value) > 64:
        return None
    value = value.strip().lower().removeprefix("alpha ")
    match = re.fullmatch(_VERSION, value)
    if not match:
        return value
    if match["before"] and match["after"]:
        return None
    channel = match["before"] or match["after"]
    return match["number"] + (f"-{channel}" if channel else "") + (match["revision"] or "")


def _scope_transfer(query: str) -> tuple[str, str | None, bool]:
    """Resolve the evidence channel for a single directed transfer question."""
    if (len(query) > _MAX_QUERY_BYTES or not _TRANSFER_SUBJECT.search(query)
            or _TRANSFER_UNRELATED.search(query.rstrip(" ?!."))):
        return query, None, False
    labels = list(_TRANSFER_CHANNEL.finditer(query))
    if {label["channel"].lower() for label in labels} != {"ptu", "live"} or len(labels) != 2:
        return query, None, False
    actions = list(_TRANSFER_ACTION.finditer(query))
    if len(actions) != 1:
        return query, None, False
    action = actions[0]
    # Detect roles around the complete build label, while preserving any
    # explicitly versioned label for the existing build conflict checks.
    versions = {
        match.start(role): match
        for match in _INLINE_BUILD.finditer(query)
        for role in ("before", "after")
        if match[role]
    }
    starts = {label.start(): versions[label.start()].start("build") if label.start() in versions
              else label.start() for label in labels}
    destinations = [label for label in labels if _TRANSFER_TO.search(query[:starts[label.start()]])]
    if len(destinations) != 1:
        return query, None, False
    destination = destinations[0]
    source = next(label for label in labels if label is not destination)
    destination_version = versions.get(destination.start())
    destination_end = max(destination.end(), destination_version.end() if destination_version else 0)
    source_version = versions.get(source.start())
    source_end = max(source.end(), source_version.end() if source_version else 0)
    if action.end() > destination.start() or not _TRANSFER_END.match(query[destination_end:]):
        return query, None, False
    if not (_TRANSFER_FROM.search(query[:starts[source.start()]]) or
            (source.start() < destination.start()
             and _TRANSFER_SUBJECT.match(_TRANSFER_POSSESSIVE.sub("", query[source_end:])))):
        return query, None, False

    forward = source["channel"].lower() == "ptu"
    if forward:
        omitted = destination
    elif action[0].lower().startswith("cop") and (
        _COPY_ACCOUNT_AFTER.match(query[action.end():]) or _COPY_ACCOUNT_BEFORE.search(query[:action.start()])
    ):
        # Account copying is documented as a PTU setup procedure.
        omitted = source
    else:
        raise ValueError("conflicting_game_builds")
    if omitted.start() in versions:
        return query, None, False
    return query[:omitted.start()] + " " + query[omitted.end():], "ptu", forward


def scope_query(query: str, game_build: str | None) -> tuple[str, str | None]:
    """Keep version words out of full-text ranking. Never loosen a requested build."""
    query = query.strip()
    scope = _build_key(game_build)
    if game_build is not None and scope is None:
        raise ValueError("invalid_game_build")

    query, transfer_channel, normalize_transfer = _scope_transfer(query)
    app_numbers = {
        match.start("number")
        for pattern in (_COMPANION_RELEASE, _DEVICE_RELEASE)
        for match in pattern.finditer(query)
    }

    def extract(match):
        nonlocal scope
        if match.start("number") in app_numbers:
            return match[0]
        label = match["build"].lower()
        if not (match["cue"] or match["before"] or match["after"] or label.startswith("v")
                or label.count(".") >= 2 or label.endswith(".0") or match.start() == 0
                or not query[match.end():].strip(" ?.!")):
            return match[0]
        key = _build_key(label)
        if key is None:
            raise ValueError("invalid_game_build")
        if scope and scope != key:
            # A tool may pass just the version or spell the Alpha 5 release
            # differently from the player. Keep numbered revisions exact.
            stated_name = _ALPHA_5_SHORT_NAMES.get(key, key)
            supplied_name = _ALPHA_5_SHORT_NAMES.get(scope, scope)
            if stated_name.startswith(supplied_name + "-"):
                scope = key
            elif stated_name != supplied_name and not supplied_name.startswith(stated_name + "-"):
                raise ValueError("conflicting_game_builds")
        else:
            scope = key
        return " "

    topic = _INLINE_BUILD.sub(extract, query).strip()
    channels = {match[0].lower() for match in _CHANNEL_LABEL.finditer(topic)}
    if transfer_channel:
        channels.add(transfer_channel)
    if len(channels) > 1:
        raise ValueError("conflicting_game_builds")
    if channels:
        channel = channels.pop()
        version = re.fullmatch(_VERSION, scope or "")
        if not scope:
            scope = channel
        elif version and not version["after"]:
            scope = f"{scope}-{channel}"
        elif (version["after"] if version else scope) != channel:
            raise ValueError("conflicting_game_builds")
        topic = _CHANNEL_LABEL.sub(" ", topic).strip()
    if normalize_transfer:
        topic = _TRANSFER_ACTION.sub("transfer", topic, count=1)
        topic = _TRANSFER_SUBJECT.sub(lambda match: _TRANSFER_ALIASES.get(match[0].lower(), match[0]), topic)
    return topic, scope


def build_matches(value: object, requested: str | None) -> bool:
    """An unnumbered channel may use that channel's explicitly labelled evidence only."""
    if requested is None:
        return True
    actual = _build_key(value)
    if actual == requested:
        return True
    if actual and re.fullmatch(_CHANNEL, requested):
        match = re.fullmatch(_VERSION, actual)
        return bool(match and match["after"] == requested)
    return False


def _score(
    terms: tuple[str, ...], *, title: str, heading: str, text: str,
    summary: str = "",
) -> tuple[int, int]:
    title_terms = set(_QUERY_WORD.findall(title.lower()))
    heading_terms = set(_QUERY_WORD.findall(heading.lower()))
    summary_terms = set(_QUERY_WORD.findall(summary.lower()))
    text_terms = set(_QUERY_WORD.findall(_LINK.sub("", text.lower())))
    title_hits = len(set(terms) & title_terms)
    heading_hits = len(set(terms) & heading_terms)
    text_hits = len(set(terms) & text_terms)
    summary_hits = len(set(terms) & summary_terms)
    # The guide index describes the whole page. It cannot substantiate an
    # unrelated section just because that section has the requested patch.
    if summary_hits and not (heading_hits or text_hits or title_hits):
        return 0, 0
    return 4 * title_hits + 3 * heading_hits + 2 * summary_hits + text_hits, len(
        set(terms) & (title_terms | heading_terms | summary_terms | text_terms)
    )


_NOTE_SCAFFOLD = frozenset({
    "did", "we", "our", "you", "me", "tell", "said", "say", "told", "remember",
    "recall", "remind", "note", "notes", "noted", "please", "have", "had", "know",
})


def _note_terms(query: str) -> list[str]:
    # Keep the qualifier in "Daymar fuel" and the number in "Pad 12".
    query = re.sub(r"^where\s+(?:did (?:we|i|you)|have (?:we|i|you))\s+"
                   r"(?:leave|left|put|store|stash|park)\b", "", query.strip(), flags=re.I)
    terms = [w for w in _query_terms(query) if w not in _NOTE_SCAFFOLD]
    terms += re.findall(r"(?<![\w.])\d+(?!\w|\.\d)", query)
    return list(dict.fromkeys(terms))


def _covers_note_terms(extra: set[str], evidence: str) -> bool:
    if not extra:
        return True
    words = set(_QUERY_WORD.findall(evidence.lower())) | set(re.findall(r"\b\d+\b", evidence))
    return extra.issubset(words)


def _note_body(text: str) -> tuple[str, tuple[str, ...]]:
    """Accept only a simple aliases list. Never interpret other vault metadata."""
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return text, ()
    header, end, body = text[4:].partition("\n---\n")
    if not end or len(header) > 2048 or not header.startswith("aliases:"):
        return "", ()
    field, _, block = header.partition("\n")
    value = field[8:].strip()
    if not value:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if any(not line.startswith("- ") for line in lines):
            return "", ()
        values = [line[2:].strip() for line in lines]
    elif not block.strip() and value.startswith("[") and value.endswith("]"):
        values = [item.strip() for item in value[1:-1].split(",")] if value[1:-1].strip() else []
    else:
        return "", ()
    if len(values) > 16:
        return "", ()
    names = []
    for item in values:
        if len(item) >= 2 and item[0] == item[-1] and item[0] in "\"'":
            item = item[1:-1]
        if not re.fullmatch(r"[^\W_][\w .’'-]{0,79}", item) or not _query_terms(item):
            return "", ()
        names.append(item)
    return body.lstrip("\n"), tuple(names)


def _spoken_name(value: str) -> str:
    # Keep numbers and hyphens so similar call signs stay distinct.
    words = re.findall(r"\w+(?:[-']\w+)*", value.casefold().replace("’", "'"))
    return " " + " ".join(words) + " "


def _excerpt(value: str) -> str:
    value = value.strip()
    if len(value) <= _MAX_EXCERPT_CHARS:
        return value
    return value[:_MAX_EXCERPT_CHARS].rsplit(" ", 1)[0].rstrip() + "…"


class WikiReference:
    """Search only the canonical local index and a separately labeled local cache."""

    @staticmethod
    def search_curated(
        wiki_root: Path, query: object, *, game_build: object = None,
        limit: int = _MAX_RESULTS,
    ) -> dict[str, Any]:
        terms = _query_terms(query)
        if not terms or type(limit) is not int or not 1 <= limit <= _MAX_RESULTS:
            return {"status": "unknown", "reason": "invalid_or_empty_query", "references": []}
        requested_build = _build_key(game_build) if game_build is not None else None
        if game_build is not None and requested_build is None:
            return {"status": "unknown", "reason": "invalid_game_build", "references": []}
        # The launch guide uses LIVE for the commonly requested release name.
        # Numbered revisions, notes and imports keep their own evidence scopes.
        launch_guide_build = {
            "5.0": "5.0.0-live",
            "5.0.0": "5.0.0-live",
            "5.0-live": "5.0.0-live",
            "5.0.0-ptu": "5.0-ptu",
        }.get(requested_build)
        try:
            topics = _indexed_pages(Path(wiki_root))
            releases = _companion_releases(query)
            candidates = []
            for slug, title, summary in topics:
                try:
                    text = _decode(Path(wiki_root) / slug, _MAX_PAGE_BYTES)
                except (OSError, UnicodeError, ValueError):
                    continue
                for section in _parse_game_page(slug, title, text):
                    score, matched = _score(
                        terms, title=section["title"], heading=section["heading"],
                        text=section["text"], summary=summary,
                    )
                    if not matched or matched < min(2, len(terms)):
                        continue
                    if releases and not releases.issubset(_companion_releases(section["text"], include_list=True)):
                        continue
                    scoped_build = section["game_build"]
                    if not build_matches(scoped_build, requested_build) and not (
                        slug == "alpha-5.md" and launch_guide_build
                        and build_matches(scoped_build, launch_guide_build)
                    ):
                        continue
                    result = {
                        "title": section["title"],
                        "section": section["heading"],
                        "reviewed": section["reviewed"],
                        "game_build": scoped_build,
                        "game_build_state": "matched" if scoped_build else "unknown",
                        "excerpt": _excerpt(section["text"]),
                        "citation": section["page_url"],
                        "source_links": list(section["links"]),
                        "source_kind": "curated_project_reference",
                        "live_state": False,
                    }
                    exact = matched == len(terms)
                    candidates.append((score, exact, result))
            candidates.sort(key=lambda item: (-item[0], item[2]["title"], item[2]["section"]))
            selected = [item[2] for item in candidates[:limit]]
            if not selected:
                return {"status": "unknown", "reason": "no_reviewed_match", "references": []}
            return {
                "status": "reference", "references": selected,
                "exact_curated_match": any(item[1] for item in candidates[:limit]),
            }
        except (OSError, UnicodeError, ValueError):
            return {
                "status": "unavailable",
                "reason": "reviewed_index_unavailable",
                "references": [],
            }

    @staticmethod
    def search_notes(
        notes_root: Path, query: object, *, game_build: object = None,
        limit: int = _MAX_RESULTS,
    ) -> list[dict[str, Any]]:
        """Return reviewed Markdown references only when the name is unambiguous."""
        return WikiReference.resolve_notes(notes_root, query, game_build=game_build, limit=limit)[0]

    @staticmethod
    def resolve_notes(
        notes_root: Path, query: object, *, game_build: object = None,
        limit: int = _MAX_RESULTS,
    ) -> tuple[list[dict[str, Any]], list[str]]:
        """Return matching passages or a choice of titles for a shared nickname."""
        terms = _query_terms(query)
        if not terms or type(limit) is not int or not 1 <= limit <= _MAX_RESULTS:
            return [], []
        requested_build = _build_key(game_build) if game_build is not None else None
        if game_build is not None and requested_build is None:
            return [], []
        root = Path(notes_root)
        try:
            if (not root.is_dir() or root.is_symlink()
                    or root.resolve() != root.parent.resolve() / root.name):
                return [], []
            candidates = []
            spoken = _spoken_name(str(query))
            requested = set(_note_terms(str(query)))
            matches: dict[str, dict[str, str]] = {}
            alias_keys: set[str] = set()
            for path in sorted(root.glob("*.md")):
                if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}\.md", path.name) is None:
                    continue
                if (path.stem.casefold().startswith("draft-") or path.is_symlink()
                        or not path.is_file()):
                    continue
                try:
                    text, aliases = _note_body(_decode(path, _MAX_PAGE_BYTES))
                except (OSError, UnicodeError, ValueError):
                    continue
                title_line = text.partition("\n")[0]
                if not title_line.startswith("# "):
                    continue
                title = title_line[2:].strip()
                citation = "local-wiki:" + path.stem
                sections = [s for s in _parse_game_page(path.name, title, text, citation=citation)
                            if build_matches(s["game_build"], requested_build)]
                if not sections:
                    continue
                named = False
                for name in (title, *aliases):
                    key = _spoken_name(name)
                    if key.strip() and key in spoken:
                        extra = requested - set(_note_terms(key))
                        if extra and not _covers_note_terms(extra, title + " " + " ".join(
                            s["heading"] + " " + s["text"] for s in sections
                        )):
                            continue
                        matches.setdefault(key, {})[path.name] = title
                        if name in aliases:
                            alias_keys.add(key)
                            named = True
                for section in sections:
                    score, matched = _score(
                        terms, title=section["title"], heading=section["heading"],
                        text=section["text"],
                    )
                    if not named and matched < min(2, len(terms)):
                        continue
                    scoped_build = section["game_build"]
                    candidates.append((path.name, score, matched, {
                        "title": section["title"], "section": section["heading"],
                        "reviewed": section["reviewed"], "game_build": scoped_build,
                        "game_build_state": "matched" if scoped_build else "unknown",
                        "excerpt": _excerpt(section["text"]), "citation": section["page_url"],
                        "source_links": list(section["links"]),
                        "source_kind": "deployment_curated_note", "live_state": False,
                    }))
            selected: set[str] = set()
            for key in sorted(alias_keys):
                # A fully spoken title (e.g. North Depot) beats a shorter alias (Depot).
                if any(key in other and other != key for other in matches):
                    continue
                owners = matches[key]
                if len(owners) > 1:
                    return [], sorted(owners.values(), key=str.casefold)[:6]
                selected.update(owners)
            if selected:
                ranked = [(score, {**row, "matched_by": "alias"})
                          for name, score, _, row in candidates if name in selected]
            else:
                ranked = [(score, row) for _, score, hits, row in candidates
                          if hits >= min(2, len(terms))]
            ranked.sort(key=lambda item: (-item[0], item[1]["title"], item[1]["section"]))
            return [item[1] for item in ranked[:limit]], []
        except (OSError, RuntimeError):
            return [], []

    @staticmethod
    def search_community(query: object, db_path: Path | str | None = None,
                         *, limit: int = _MAX_RESULTS) -> list[dict[str, Any]]:
        """Read bounded, cited excerpts from the local community wiki FTS cache."""
        terms = _query_terms(query)
        if (not terms or type(limit) is not int or not 1 <= limit <= _MAX_RESULTS):
            return []
        path = community_db_path(db_path)
        if not path.is_file():
            return []
        match = " OR ".join('"' + term.replace('"', '""') + '"' for term in terms)
        try:
            uri = path.resolve().as_uri() + "?mode=ro"
            with closing(sqlite3.connect(uri, uri=True, timeout=1.0)) as connection:
                connection.execute("PRAGMA query_only=ON")
                rows = connection.execute(
                    "SELECT pages.pageid, pages.title, pages.revision, pages.timestamp, "
                    "pages.extract, page_sources.url, page_sources.publisher, "
                    "page_sources.retrieved_at FROM page_search "
                    "JOIN pages ON pages.pageid = page_search.rowid "
                    "LEFT JOIN page_sources ON page_sources.pageid = pages.pageid "
                    "JOIN wiki_urls ON wiki_urls.url = page_sources.url "
                    "WHERE page_search MATCH ? AND pages.extract != '' "
                    "AND wiki_urls.status = 'indexed' "
                    "AND page_sources.publisher = 'Star Citizen Wiki' "
                    "ORDER BY bm25(page_search), pages.title LIMIT ?",
                    (match, limit),
                ).fetchall()
        except (OSError, sqlite3.Error, ValueError):
            return []
        results = []
        for (
            pageid, title, revision, timestamp, extract, source_url, publisher, retrieved_at
        ) in rows:
            if (type(pageid) is not int or pageid <= 0
                    or (revision is not None and (type(revision) is not int or revision <= 0))
                    or type(title) is not str or not title.strip()
                    or (timestamp is not None
                        and (type(timestamp) is not str or len(timestamp) > 40))
                    or type(extract) is not str or not extract.strip()
                    or type(source_url) is not str or not source_url.startswith("https://")
                    or type(publisher) is not str or not publisher.strip()
                    or type(retrieved_at) is not str or len(retrieved_at) > 40):
                continue
            if not _eligible_public_citation(source_url):
                continue
            is_community = publisher == "Star Citizen Wiki"
            citation = (
                _COMMUNITY_SOURCE.format(revision)
                if is_community and type(revision) is int else source_url
            )
            results.append({
                "title": title[:256],
                "excerpt": _excerpt(extract),
                "revision": revision,
                "timestamp": timestamp,
                "retrieved_at": retrieved_at,
                "publisher": publisher,
                "citation": citation,
                "source_kind": ("community_wiki_unverified_reference" if is_community
                                else "locally_cached_publisher_reference"),
                "attribution": ("Star Citizen Wiki, CC BY-SA 4.0" if is_community
                                else publisher),
                "game_build": None,
                "game_build_state": "unknown",
                "live_state": False,
            })
        return results

    @staticmethod
    def search_catalog(query: object, db_path: Path | str | None = None,
                       *, limit: int = _MAX_RESULTS) -> list[dict[str, Any]]:
        """Return cited title/link candidates; body vocabulary is discovery, not evidence."""
        terms = _query_terms(query)
        if not terms or type(limit) is not int or not 1 <= limit <= _MAX_RESULTS:
            return []
        path = community_db_path(db_path)
        if not path.is_file():
            return []
        match = " OR ".join('"' + term.replace('"', '""') + '"' for term in terms)
        try:
            uri = path.resolve().as_uri() + "?mode=ro"
            with closing(sqlite3.connect(uri, uri=True, timeout=1.0)) as connection:
                connection.execute("PRAGMA query_only=ON")
                title_rows = connection.execute(
                    "SELECT catalog_search.url, catalog_search.title, catalog_search.publisher "
                    "FROM catalog_search JOIN wiki_urls "
                    "ON wiki_urls.url = catalog_search.url "
                    "WHERE catalog_search MATCH ? AND wiki_urls.status != 'removed' "
                    "ORDER BY bm25(catalog_search), title LIMIT ?",
                    (match, limit),
                ).fetchall()
                has_vocabulary = connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='page_vocabulary'"
                ).fetchone()
                if has_vocabulary:
                    body_rows = connection.execute(
                        # Materialize the ranked matches once. Joining both FTS tables
                        # directly can repeat the full-text search for every catalog URL.
                        """WITH hits AS MATERIALIZED (
                            SELECT page_sources.url AS url, bm25(page_vocabulary) AS relevance
                            FROM page_vocabulary
                            JOIN page_sources ON page_sources.pageid = page_vocabulary.rowid
                            JOIN wiki_urls ON wiki_urls.url = page_sources.url
                            WHERE page_vocabulary MATCH ? AND wiki_urls.status != 'removed'
                            AND page_sources.publisher = 'Star Citizen Wiki'
                        )
                        SELECT catalog_search.url, catalog_search.title, catalog_search.publisher
                        FROM catalog_search JOIN hits ON hits.url = catalog_search.url
                        ORDER BY hits.relevance, catalog_search.title LIMIT ?""",
                        (match, limit),
                    ).fetchall()
                else:
                    # Existing databases acquire this index on their next paced refresh.
                    body_rows = []
        except (OSError, sqlite3.Error, ValueError):
            return []
        results = []
        seen = set()
        for rows, matched_on in ((body_rows, "body_vocabulary"), (title_rows, "title")):
            for url, title, publisher in rows:
                if (type(url) is not str or type(title) is not str or not title.strip()
                    or type(publisher) is not str or not publisher.strip()):
                    continue
                if url in seen or not _eligible_public_citation(url):
                    continue
                seen.add(url)
                results.append({
                    "title": title[:256], "citation": url,
                    "publisher": publisher[:128],
                    "source_kind": "cached_catalog_candidate",
                    "matched_on": matched_on,
                    "insufficient_evidence": True,
                    "game_build": None, "game_build_state": "unknown", "live_state": False,
                })
        return results[:limit]
