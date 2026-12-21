"""Names and one-step links on the player's existing reviewed note revisions."""
import re
import sqlite3
from contextlib import closing, contextmanager

from .reference import (
    _covers_note_terms, _note_terms, _query_terms, _spoken_name, build_matches, community_db_path,
)

# A separate table keeps existing libraries readable without a migration on lookup.
SCHEMA = """
CREATE TABLE IF NOT EXISTS note_context (
    slug TEXT NOT NULL, revision INTEGER NOT NULL, kind TEXT NOT NULL,
    value TEXT NOT NULL, key TEXT NOT NULL,
    PRIMARY KEY(slug, revision, kind, key)
);
CREATE INDEX IF NOT EXISTS note_context_target ON note_context(kind, key);
"""
_ACTIVE = """n.status='reviewed' AND n.revision=(
    SELECT max(r.revision) FROM note_revisions r WHERE r.slug=n.slug AND r.status!='draft'
)"""
_FIELDS = """n.slug, n.title, n.finding AS excerpt, n.source AS citation, n.game_build,
             n.revision, n.recorded_at"""


def _names(value, kind):
    if value is None:
        return None
    if not isinstance(value, str) or len(value) > 800 or len(value.split(",")) > 8:
        raise ValueError(f"Use at most eight comma-separated {kind}.")
    entries = {}
    for piece in value.split(",") if value.strip() else ():
        item = piece.strip()
        if kind == "aliases":
            if not re.fullmatch(r"[^\W_][\w .’'-]{0,79}", item) or not _query_terms(item):
                raise ValueError("Use short spoken names, separated by commas.")
            key = _spoken_name(item)
        else:
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", item) or len(item) > 100:
                raise ValueError("Use existing topic IDs for related notes.")
            key = item
        entries.setdefault(key, item)
    return entries


def context_at(db, slug, revision):
    values = {"aliases": {}, "related": {}}
    for kind, key, value in db.execute(
        "SELECT kind,key,value FROM note_context WHERE slug=? AND revision=? ORDER BY rowid",
        (slug, revision),
    ):
        values[kind][key] = value
    return values


def revision_context(db, slug, status, build, aliases, related):
    if status != "reviewed" and (aliases is not None or related is not None):
        raise ValueError("Only confirmed notes can set alternate names or links.")
    result = {"aliases": {}, "related": {}}
    if status != "reviewed":
        return result
    prior = db.execute(f"SELECT revision, game_build FROM note_revisions n WHERE n.slug=? AND {_ACTIVE}",
                       (slug,)).fetchone()
    if prior and prior[1] == build:
        result = context_at(db, slug, prior[0])
    for kind, supplied in (("aliases", aliases), ("related", related)):
        entries = _names(supplied, kind)
        if entries is not None:
            result[kind] = entries
    return result


def save_context(db, slug, revision, context, build, explicit_links):
    for kind, entries in context.items():
        for key, value in entries.items():
            if kind == "related":
                other = db.execute(f"SELECT game_build FROM note_revisions n WHERE n.slug=? AND {_ACTIVE}",
                                   (key,)).fetchone()
                if key == slug or not other or other[0] != build:
                    if explicit_links:
                        raise ValueError("Link a different reviewed topic with the same build.")
                    continue
            db.execute("INSERT INTO note_context VALUES (?,?,?,?,?)", (slug, revision, kind, value, key))


@contextmanager
def reader(db_path):
    path = community_db_path(db_path)
    if not path.is_file():
        yield None, False
        return
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.create_function("build_matches", 2, build_matches, deterministic=True)
        db.execute("BEGIN")
        tables = {r[0] for r in db.execute(
            "SELECT name FROM sqlite_master WHERE name IN ('note_revisions','note_context')"
        )}
        yield (db if "note_revisions" in tables else None), "note_context" in tables


def history(slug, db_path, before):
    with reader(db_path) as (db, contextual):
        if db is None:
            return []
        rows = [dict(row) for row in db.execute("""SELECT * FROM note_revisions WHERE slug=?
                AND (? IS NULL OR revision < ?) ORDER BY revision DESC LIMIT 10""", (slug, before, before))]
        if contextual:
            for row in rows:
                for kind, entries in context_at(db, slug, row["revision"]).items():
                    if entries:
                        row[kind] = ", ".join(entries.values())
        return rows


def topics(query, db_path):
    """Resolve an existing nickname to the latest edit ID, even during a draft."""
    with reader(db_path) as (db, contextual):
        if db is None or not contextual:
            return []
        return [dict(r) for r in db.execute(f"""
            SELECT e.slug,e.title,e.revision,e.status,e.game_build,1 AS exact
            FROM note_context c JOIN note_revisions n ON n.slug=c.slug AND n.revision=c.revision
            JOIN note_revisions e ON e.slug=n.slug AND e.revision=(
                SELECT max(r.revision) FROM note_revisions r WHERE r.slug=e.slug)
            WHERE c.kind='aliases' AND c.key=? AND {_ACTIVE} ORDER BY e.slug LIMIT 6
        """, (_spoken_name(query),))]


def _linked_titles(db, row):
    # Either end can discover a link. Both endpoints must still be current.
    return [dict(r) for r in db.execute(f"""
        WITH edges AS (
            SELECT key AS slug FROM note_context
             WHERE slug=?1 AND revision=?2 AND kind='related'
            UNION
            SELECT c.slug FROM note_context c JOIN note_revisions n
              ON c.slug=n.slug AND c.revision=n.revision
             WHERE c.kind='related' AND c.key=?1 AND {_ACTIVE}
        )
        SELECT n.slug,n.title FROM edges e JOIN note_revisions n ON e.slug=n.slug
        WHERE {_ACTIVE} AND n.game_build IS ?3
        ORDER BY n.title,n.slug LIMIT 3
    """, (row["slug"], row["revision"], row["game_build"]))]


def _named(db, query, build):
    spoken = _spoken_name(query)
    matches = {}
    terms = set(_note_terms(query))
    for r in db.execute(f"""SELECT {_FIELDS},c.key FROM note_context c JOIN note_revisions n
        ON n.slug=c.slug AND n.revision=c.revision
        WHERE c.kind='aliases' AND instr(?,c.key)>0 AND {_ACTIVE} AND build_matches(n.game_build,?)
        ORDER BY length(c.key) DESC, n.slug""", (spoken, build)):
        row = dict(r)
        key = row.pop("key")
        # A nickname alone cannot erase a different place or another subject.
        extra = terms - set(_note_terms(key))
        if not _covers_note_terms(extra, row["title"] + " " + row["excerpt"]):
            continue
        if not any(key in other and key != other for other in matches):
            matches.setdefault(key, {})[row["slug"]] = row
    return {slug: row for group in matches.values() for slug, row in group.items()}


def search(query, build, db_path):
    with reader(db_path) as (db, contextual):
        if db is None:
            return [], []
        named = _named(db, query, build) if contextual else {}
        exact = db.execute(f"""SELECT {_FIELDS} FROM note_revisions n
            WHERE n.slug=? AND {_ACTIVE} AND build_matches(n.game_build,?)""",
                           (query.strip().lower(), build)).fetchone()
        if exact:
            rows = [dict(exact)]
        elif len(named) > 1:
            return [], list(named.values())[:6]
        elif named:
            rows = [{**r, "matched_by": "alias"} for r in named.values()]
        else:
            terms = _note_terms(query)
            if not terms:
                return [], []
            match = " AND ".join('"' + word + '"' for word in terms)
            rows = [dict(r) for r in db.execute(f"""
                SELECT {_FIELDS} FROM current_notes JOIN note_revisions n ON n.slug=current_notes.slug
                WHERE current_notes MATCH ? AND {_ACTIVE} AND build_matches(n.game_build,?)
                ORDER BY bm25(current_notes,0,4,1), n.slug LIMIT 3
            """, (match, build))]
        for row in rows:
            if contextual and (links := _linked_titles(db, row)):
                row["related_topics"] = links
            row["source_kind"] = "reviewed_local_note" if row["citation"] else "local_observation"
            row["live_state"] = False
        return rows, []
