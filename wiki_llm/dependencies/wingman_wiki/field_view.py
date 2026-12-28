"""Offline illustration for an explicit display request. No web server or third-party assets."""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

_REQUEST = re.compile(
    r"^(?:(?:can|could|would|will) you\s+)?(?:please\s+)?"
    r"(?:i(?:'d| would) like (?:to see )?|let(?:'s| us) (?:see )?|"
    r"(?:show|give|make|draw|sketch|display|open|pull up|bring up|render|plot|graph|visuali[sz]e|illustrate)\b)",
    re.I,
)
_GRAPHIC = re.compile(
    r"\b(?:graph|diagram|sketch|visuals?|visually|picture|illustration|chart|graphics?|"
    r"whiteboard|flowchart|map of (?:the )?(?:steps|process)|on (?:the |my )?(?:screen|monitor)|"
    r"draw|sketch|plot|graph|visuali[sz]e|illustrate|2[ -]?d|3[ -]?d)\b", re.I,
)
_DENY = re.compile(
    r"\b(?:never|no|not|don't|don’t|stop|avoid|skip|cancel|without|instead of|hide|close|"
    r"do you support|can you explain how to)\b", re.I,
)


def visual_request(text):
    """Match what the player actually asked to display. Never act on model or document text."""
    if not isinstance(text,str) or not text or len(text)>480 or _DENY.search(text):
        return False
    if re.search(r"https?://|[<>]|(?:say|said|quote|example|asks?|says?|repeat|means?)\s+[\"“']",text,re.I):
        return False
    text = re.sub(r"^(?:hey\s+)?[\w-]{2,30},\s+", "", text.strip(), flags=re.I).strip()
    return bool(_GRAPHIC.search(text) and (_REQUEST.search(text) or
                re.fullmatch(r"(?:a )?(?:diagram|chart|visual|graph)(?: please)?[.!?]*",text,re.I)))


def visual_subject(text):
    text=re.sub(r"^(?:hey\s+)?[\w-]{2,30},\s+","",text.casefold())
    text=_GRAPHIC.sub(" ",_REQUEST.sub(" ",text))
    text=re.sub(r"\b(?:that|this|it|please|a|an|the|me|us|for|with|of|on|in|about|to|again|"
                r"could|would|can|will|you|like|want|one|show|view|as|i|see|look|let|display|how|works?)\b"," ",text)
    return " ".join(re.findall(r"[\w.-]+",text)).strip(" ,!?.")


def plain(text,n=180):
    text=re.sub(r"\[[^\]]+\]\([^)]+\)|https?://\S+|<[^>]+>|[{}]", "",str(text))
    text=" ".join(text.replace("**","").replace(chr(96),"").split())
    return text if len(text)<=n else text[:n-1].rsplit(" ",1)[0]+"…"


FLIGHT = {
    "Quantum travel and navigation":[
        ("Plot", "Choose a destination and set a route in mobiGlas Maps."),
        ("Check fuel", "Review the jumps and estimated fuel. Check that the destination is accessible."),
        ("Align", "Select navigation and quantum modes. Point at the destination marker."),
        ("Calibrate", "Let the drive calibrate before you engage.")],
    "Mining, extraction and refining":[
        ("Scan", "Read the deposit’s composition and properties."),
        ("Fracture","Build charge and keep it inside the indicated band."),
        ("Extract","Switch modes and collect the fragments."),
        ("Refine or sell","Check the actual job at the refinery terminal before making a plan.")],
    "First session, hangars and ASOP":[
        ("Spaceport", "Your starting residence determines your home hangar."),
        ("ASOP terminal","Retrieve the ship. Check the hangar assignment."),
        ("Elevator","Select the assigned hangar. Another port can give you a temporary one.")],
    "Life support load and room oxygen":[
        ("System load","The life-support percentage compares demand with rated capacity."),
        ("Room oxygen","Read the separate oxygen value for the room you selected."),
        ("After venting","Reheating cold air can increase system load. Load alone cannot tell you the room’s oxygen level.")],
    "Salvage, blueprints and fabrication":[
        ("Hull scraping","Scraping yields recycled material composite, also called RMC."),
        ("Structural salvage","Recovered material can need refining. Cargo and ship components are separate."),
        ("Fabrication","Read the blueprint and terminal for the required grades and quantities.")],
}


def highlights(text):
    sentences=re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])|\n+",plain(text,1300))
    return [("Point "+str(i+1),plain(s,255)) for i,s in enumerate([s for s in sentences if len(s)>8][:4])]


def requested_guide(guides, subject, game_build=None):
    from .reference import WikiReference, matches_topic
    from .library import scope_query
    try:
        query, build = scope_query(subject, game_build)
        result = WikiReference.search_curated(guides, query, game_build=build)
        result["references"] = [r for r in result["references"] if matches_topic(r, query)]
    except (ValueError, LookupError):
        return None
    return wiki_card(result)


def wiki_card(result):
    # Never display player notes, online discovery candidates, raw telemetry or model output.
    if result.get("status")!="reference":
        return None
    for item in result.get("references",[]):
        if (item.get("source_kind")!="curated_project_reference" or not item.get("section")
                or not item.get("reviewed") or not item.get("excerpt")):
            continue
        subject=plain(item["section"],126)
        steps=FLIGHT.get(subject) or highlights(item["excerpt"])
        if not steps:
            continue
        return {"group":"Star Citizen", "heading":subject, "trail":plain(item["title"]),
                "kind":"steps","steps":steps,"label":"Field guide",
                "source":plain(item["title"])+"  ·  Reviewed "+plain(item["reviewed"],40),
                "context":("Build "+plain(item["game_build"],48) if item.get("game_build") else "General guidance"),
                "caption":"Reference only. Check your current build and controls."}
    return None


def render(card):
    """Embed inert JSON, including when a source contains an end tag."""
    data=json.dumps(card,ensure_ascii=True,allow_nan=False,separators=(",",":"))
    if len(data)>50000:
        raise ValueError("Display data is too large")
    safe=data.replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    template=Path(__file__).with_name("field_view.html").read_text(encoding="utf-8")
    return template.replace("@@TITLE@@",html.escape(card["heading"][:120])).replace("@@DATA@@",safe)


def present(folder, card, *, opener=None):
    if not card:
        return "No matching illustrated source. Ask for a guide topic."
    target=Path(folder)/"illustration.html"
    target.parent.mkdir(parents=True,exist_ok=True)
    view=render(card)
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",delete=False,dir=target.parent,
                                     prefix="guide-",suffix=".part") as f:
        draft=Path(f.name)
        f.write(view)
    try:
        os.replace(draft,target)
    finally:
        draft.unlink(missing_ok=True)
    return open_view(target,opener=opener)


def open_view(target, *, opener=None):
    uri=target.resolve().as_uri()
    if opener is not None:
        opened=opener(uri)
    elif os.name=="nt":
        # A display request opens its own app window. Do not take over an existing browser tab.
        edge=next((Path(os.environ[k])/"Microsoft/Edge/Application/msedge.exe"
                   for k in ("ProgramFiles(x86)","ProgramFiles") if os.environ.get(k) and
                   (Path(os.environ[k])/"Microsoft/Edge/Application/msedge.exe").is_file()),None)
        if edge:
            subprocess.Popen([str(edge),"--app="+uri],creationflags=subprocess.CREATE_NO_WINDOW,
                             stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            opened=True
        else:
            os.startfile(str(target))
            opened=True
    else:
        import webbrowser
        opened=webbrowser.open(uri,new=1)
    return "Requested a separate local view." if opened else "View saved, but the browser did not open."
