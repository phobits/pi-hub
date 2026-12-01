"""Plattensammlung vom recordstore auf dem pi5 für den Platten-Screen.

recordstore (eigenes Repo, Docker auf dem pi5, Port 8095) gleicht die
Discogs-Sammlung ab und hält die Cover lokal. Dieser Provider liest **auf
Abruf** wie der pi5-Status (#24): das Frontend fragt ``/api/records`` nur,
solange der Platten-Screen sichtbar ist. Kein Scheduler-Job, kein Abschnitt in
``DashboardState``, kein ``last_good.json``.

Was der Screen braucht, rechnet der Server aus, damit der Zero nie die ganze
Sammlung als JSON parst: die Zahl, die neuesten Platten und einen Vorschlag.
Der Vorschlag bevorzugt selten Aufgelegtes (Gewicht ``1 / (1 + plays)``).

Geschrieben wird nur der „Aufgelegt“-Zähler des recordstore (lokal dort, nie
Discogs). Cover kommen über ``/media/records/…``: klein unverändert vom
recordstore, groß einmal auf 440 px verkleinert und im Datenordner gecacht —
der Zero dekodiert kein 1200-px-JPEG.
"""
from __future__ import annotations

import io
import logging
import random
import re
import threading
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from smart_display.config import AppConfig
from smart_display.http_client import HttpClient, HttpError
from smart_display.providers._fetch import FetchError, fetch_json

LOGGER = logging.getLogger(__name__)

# Mehrere Abrufe in diesem Fenster teilen sich eine Anfrage (und einen Fehler).
CACHE_TTL_SECONDS = 60.0
# Nach einem Fehlschlag bleiben die letzten guten Daten so lange mit Alter stehen.
STALE_MAX_AGE_SECONDS = 600.0
# ~400 Byte je Platte; 4 MB reichen für rund 10.000 Platten.
MAX_BYTES = 4_000_000
MAX_RECORDS = 20_000
RECENT = 4  # so viele zeigt der Screen (RECORDS_RECENT in app.js)
# Durchblättern: eine Seite = 6 × 3 Cover. Der Server sortiert und schneidet,
# der Zero bekommt nie mehr als eine Seite.
BROWSE_PAGE = 18
BROWSE_ORDERS = ("artist", "added")
# Nach einem Netzfehler fragt der Zero den pi5 so lange gar nicht: sonst warten
# fünf Cover-Anfragen hintereinander auf denselben toten Host und belegen
# Waitress-Threads, die /api/state und /health brauchen.
DOWN_SECONDS = 60.0
# Großes Cover: Bühne des Screens. Kleines: recordstores 320-px-Vorschau.
LARGE_PX = 440
MAX_COVER_BYTES = 3_000_000
MAX_CACHED_COVERS = 200
# „Rückgängig“: das Frontend bietet es 3 Minuten an; der Server lässt etwas
# Spielraum und nimmt nur Einträge zurück, die er selbst eben angelegt hat.
UNDO_SECONDS = 240.0
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

DEMO_RECORDS: list[dict[str, Any]] = [
    {"id": 9000001, "artist": "Kosmos Kantine", "title": "Seegang", "year": 1977, "color": "#3f6f8f", "plays": 2},
    {"id": 9000002, "artist": "The Velvet Orchards", "title": "Slow Fire", "year": 2024, "color": "#8f5a3f", "plays": 0},
    {"id": 9000003, "artist": "Various", "title": "Soft Focus", "year": 1980, "color": "#c8434e", "plays": 5},
    {"id": 9000004, "artist": "Nordlicht Trio", "title": "Kalte Küste", "year": 1969, "color": "#4f7f5a", "plays": 1},
    {"id": 9000005, "artist": "Mila Brandt", "title": "Zwischen den Jahren", "year": 2019, "color": "#9a7b2f", "plays": 0},
    {"id": 9000006, "artist": "Hafenstadt", "title": "Nachtfähre", "year": 1984, "color": "#5b4f8f", "plays": 3},
    {"id": 9000007, "artist": "Lumen", "title": "Glas", "year": 2001, "color": "#2f8f8a", "plays": 0},
    {"id": 9000008, "artist": "Orchester Ost", "title": "Suite für Regen", "year": 1958, "color": "#7a3f5f", "plays": 4},
    {"id": 9000009, "artist": "Feldweg", "title": "Ackerland", "year": 2011, "color": "#6f8f3f", "plays": 0},
]


def _record(raw: Any) -> dict[str, Any] | None:
    """Eine Platte aus recordstores ``/api/records``; Unbrauchbares fällt weg."""
    if not isinstance(raw, dict):
        return None
    rid = raw.get("id")
    if not isinstance(rid, int) or isinstance(rid, bool) or rid <= 0:
        return None
    year = raw.get("year")
    plays = raw.get("plays")
    color = raw.get("color")
    added = raw.get("added")
    sort = raw.get("artist_sort")
    return {
        "id": rid,
        "artist": str(raw.get("artist") or "")[:200],
        "title": str(raw.get("title") or "")[:200],
        "year": year if isinstance(year, int) and not isinstance(year, bool) and 0 < year < 3000 else None,
        "color": color if isinstance(color, str) and COLOR_RE.match(color) else None,
        "cover": raw.get("cover") is True,
        "added": added if isinstance(added, str) else None,
        "plays": plays if isinstance(plays, int) and not isinstance(plays, bool) and plays >= 0 else 0,
        # Sortiername von Discogs („Beatles, The“), wie die Wand im recordstore.
        "sort": str(sort)[:200] if isinstance(sort, str) and sort else None,
    }


class RecordstoreProvider:
    def __init__(
        self,
        config: AppConfig,
        *,
        http_client: HttpClient | None = None,
        monotonic: Callable[[], float] = time.monotonic,
        utcnow: Callable[[], datetime] | None = None,
        rng: random.Random | None = None,
    ) -> None:
        self._config = config
        self._http = http_client or HttpClient()
        self._monotonic = monotonic
        self._utcnow = utcnow or (lambda: datetime.now(timezone.utc))
        self._rng = rng or random.Random()
        self._lock = threading.Lock()
        self._cover_lock = threading.Lock()
        self._last_result: dict[str, Any] | None = None
        self._last_result_at = float("-inf")
        self._good: list[dict[str, Any]] | None = None
        self._good_at = float("-inf")
        self._good_stamp: str | None = None
        self._demo_plays: dict[int, int] = {}
        # Eben gezählte Einträge: Play-ID → (Platte, Zeitpunkt). Nur diese lassen
        # sich zurücknehmen — passend zur Platte und im Zeitfenster.
        self._recent_plays: dict[int, tuple[int, float]] = {}
        self._demo_next_pid = 1
        self._down_until = float("-inf")
        # Sortierte Liste je Reihenfolge, gültig bis _good ersetzt wird: Blättern
        # sortiert auf dem Zero nicht bei jedem Wisch die ganze Sammlung neu.
        self._browse_cache: dict[str, tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]] = {}

    # ---- Konfiguration ----------------------------------------------------

    @property
    def url(self) -> str:
        return self._config.recordstore.url.rstrip("/")

    @property
    def demo(self) -> bool:
        return not self.url and self._config.app.demo_mode

    @property
    def enabled(self) -> bool:
        return bool(self.url) or self._config.app.demo_mode

    @property
    def cover_dir(self) -> Path:
        return self._config.app.data_dir / "records-covers"

    # ---- Lesen --------------------------------------------------------------

    def status(self) -> dict[str, Any]:
        """Zahl, neueste Platten und ein Vorschlag, mit Zustand wie beim pi5."""
        if not self.enabled:
            return self._result("disabled", None, None)
        if self.demo:
            return self._result("ok", self._view(self._demo_records()), self._stamp())
        with self._lock:
            now = self._monotonic()
            if self._last_result is None or now - self._last_result_at >= CACHE_TTL_SECONDS:
                fetched = self._fetch(now)
                # Ansicht samt Vorschlag einmal je Abruf: bis zum nächsten bleibt
                # die Antwort gleich, und das Frontend rendert nichts neu.
                records = fetched.pop("records")
                fetched["data"] = self._view(records) if records is not None else None
                self._last_result = fetched
                self._last_result_at = now
            result = self._last_result
        return self._result(result["status"], result["data"], result["updated_at"], result["message"])

    def pick(self, exclude: int | None = None) -> dict[str, Any] | None:
        """Ein neuer Vorschlag aus den zuletzt geladenen Platten (ohne Abruf)."""
        records = self._demo_records() if self.demo else (self._good or [])
        return self._choose(records, exclude)

    def browse(self, page: int, order: str, letter: str | None = None) -> dict[str, Any] | None:
        """Eine Seite der ganzen Sammlung, sortiert nach Künstler oder Neuheit.

        ``letter`` (nur bei Künstler-Sortierung, „A“–„Z“ oder „#“) springt auf
        die Seite mit dem ersten Künstler dieses Buchstabens; ``page`` zählt dann nicht.

        Nutzt die zuletzt geladenen Platten; nur wenn noch nie geladen wurde,
        fragt es einmal (über ``status``, also mit Cache und Back-off).
        ``None``: keine Platten verfügbar.
        """
        if not self.enabled:
            return None
        if self.demo:
            records = self._demo_records()
        else:
            if self._good is None:
                self.status()
            records = self._good
        if records is None:
            return None
        order = order if order in BROWSE_ORDERS else BROWSE_ORDERS[0]
        ordered, firsts = self._sorted(records, order)
        pages = max(1, -(-len(ordered) // BROWSE_PAGE))
        letters: list[str] = []
        mark = None  # nach einem Sprung: Stelle des ersten Künstlers mit dem Buchstaben
        if order == "artist":
            letters = sorted(set(firsts), key=lambda c: (c != "#", c))
            if letter in letters:
                first = firsts.index(letter)
                page = first // BROWSE_PAGE + 1
                mark = first % BROWSE_PAGE
        page = min(max(page, 1), pages)
        start = (page - 1) * BROWSE_PAGE
        return {
            "count": len(ordered),
            "order": order,
            "page": page,
            "pages": pages,
            "letters": letters,
            "mark": mark,
            "records": ordered[start:start + BROWSE_PAGE],
        }

    def _sorted(self, records: list[dict[str, Any]], order: str) -> tuple[list[dict[str, Any]], list[str]]:
        cached = self._browse_cache.get(order)
        if cached is not None and cached[0] is records:
            return cached[1], cached[2]
        if order == "added":
            # Neueste zuerst (in UTC: Discogs liefert lokale Offsets); ohne
            # lesbares Datum ans Ende, dort nach Künstler.
            stamped = [(_added_utc(r), r) for r in records]
            dated = [r for _, r in sorted((p for p in stamped if p[0]), key=lambda p: p[0], reverse=True)]
            ordered = dated + sorted((r for t, r in stamped if not t), key=_artist_key)
            firsts: list[str] = []
        else:
            ordered = sorted(records, key=_artist_key)
            firsts = [_letter(r) for r in ordered]
        if not self.demo:  # Demo baut die Liste bei jedem Aufruf neu
            self._browse_cache[order] = (records, ordered, firsts)
        return ordered, firsts

    def _demo_records(self) -> list[dict[str, Any]]:
        return [{**r, "cover": False, "added": None, "plays": r["plays"] + self._demo_plays.get(r["id"], 0)}
                for r in DEMO_RECORDS]

    def _fetch(self, now: float) -> dict[str, Any]:
        try:
            if now < self._down_until:
                raise FetchError("recordstore nicht erreichbar (kurz pausiert)")
            payload = fetch_json(
                self._http,
                f"{self.url}/api/records",
                timeout=float(self._config.recordstore.timeout_seconds),
                label="recordstore",
                max_bytes=MAX_BYTES,
            )
            if not isinstance(payload, list):
                raise FetchError("recordstore: unerwartete Antwort", status=200)  # kein Netzfehler
            records = [r for r in (_record(x) for x in payload[:MAX_RECORDS]) if r is not None]
        except FetchError as exc:
            if exc.status is None and now >= self._down_until:  # Netzfehler, kein HTTP-Status
                self._down_until = now + DOWN_SECONDS
            if self._good is not None and now - self._good_at <= STALE_MAX_AGE_SECONDS:
                return {"status": "stale", "records": self._good, "updated_at": self._good_stamp, "message": str(exc)}
            return {"status": "error", "records": None, "updated_at": self._good_stamp, "message": str(exc)}
        self._good = records
        self._good_at = now
        self._good_stamp = self._stamp()
        return {"status": "ok", "records": records, "updated_at": self._good_stamp, "message": ""}

    def _view(self, records: list[dict[str, Any]]) -> dict[str, Any]:
        recent = sorted((r for r in records if r["added"]), key=lambda r: r["added"], reverse=True)[:RECENT]
        if len(recent) < RECENT:  # ohne Datum (Demo): in der gelieferten Reihenfolge auffüllen
            ids = {r["id"] for r in recent}
            recent += [r for r in records if r["id"] not in ids][: RECENT - len(recent)]
        return {"count": len(records), "recent": recent, "pick": self._choose(records, None)}

    def _choose(self, records: list[dict[str, Any]], exclude: int | None) -> dict[str, Any] | None:
        pool = [r for r in records if r["id"] != exclude] or list(records)
        if not pool:
            return None
        weights = [1.0 / (1 + r["plays"]) for r in pool]
        return self._rng.choices(pool, weights=weights, k=1)[0]

    # ---- Schreiben: nur der „Aufgelegt“-Zähler ------------------------------

    def play(self, rid: int) -> dict[str, Any]:
        """Zählt ein Auflegen; ``play_id`` ist der Eintrag im recordstore und
        macht ``unplay`` möglich (Fehltipp rückgängig)."""
        if not self.enabled:
            return {"ok": False, "message": "Plattensammlung nicht eingerichtet."}
        if self.demo:
            self._demo_plays[rid] = self._demo_plays.get(rid, 0) + 1
            pid = self._demo_next_pid
            self._demo_next_pid += 1
            self._remember_play(pid, rid)
            return {"ok": True, "message": "", "play_id": pid}
        try:  # genau ein Versuch: ein wiederholtes POST zählte doppelt
            response = self._http.post_json(
                f"{self.url}/api/records/{rid}/plays",
                {},
                timeout=float(self._config.recordstore.timeout_seconds),
                max_bytes=10_000,
                retry=False,
            )
        except (HttpError, OSError) as exc:
            LOGGER.warning("recordstore: Aufgelegt nicht gespeichert: %s", exc)
            return {"ok": False, "message": "recordstore nicht erreichbar."}
        if response.status == 404:
            return {"ok": False, "message": "Platte nicht mehr in der Sammlung."}
        if not response.ok:
            return {"ok": False, "message": f"recordstore antwortete mit {response.status}."}
        try:
            body = response.json()
        except ValueError:
            body = None
        pid = body.get("id") if isinstance(body, dict) else None
        if not isinstance(pid, int) or isinstance(pid, bool):
            pid = None
        self._count_locally(rid, +1)
        if pid is not None:
            self._remember_play(pid, rid)
        return {"ok": True, "message": "", "play_id": pid}

    def _remember_play(self, pid: int, rid: int) -> None:
        now = self._monotonic()
        self._recent_plays = {p: v for p, v in self._recent_plays.items() if now - v[1] <= UNDO_SECONDS}
        self._recent_plays[pid] = (rid, now)

    def unplay(self, rid: int, pid: int) -> dict[str, Any]:
        """Nimmt ein Auflegen zurück (nur der eine Eintrag, genau ein Versuch)."""
        if not self.enabled:
            return {"ok": False, "message": "Plattensammlung nicht eingerichtet."}
        known = self._recent_plays.get(pid)
        if known is None or known[0] != rid or self._monotonic() - known[1] > UNDO_SECONDS:
            return {"ok": False, "gone": True, "message": "Nicht mehr zurücknehmbar."}
        if self.demo:
            del self._recent_plays[pid]
            self._demo_plays[rid] = self._demo_plays.get(rid, 0) - 1
            return {"ok": True, "message": ""}
        try:  # ein wiederholtes DELETE wäre harmlos, aber nach einem Fehler weiß man nicht, ob es ankam
            response = self._http.request(
                "DELETE",
                f"{self.url}/api/plays/{pid}",
                timeout=float(self._config.recordstore.timeout_seconds),
                max_bytes=10_000,
                retry=False,
            )
        except (HttpError, OSError) as exc:
            LOGGER.warning("recordstore: Rückgängig nicht gespeichert: %s", exc)
            return {"ok": False, "message": "recordstore nicht erreichbar."}
        if response.status == 404:  # schon gelöscht (etwa im recordstore selbst)
            self._recent_plays.pop(pid, None)
            self._count_locally(rid, -1)
            return {"ok": False, "gone": True, "message": "Eintrag war schon gelöscht."}
        if not response.ok:
            return {"ok": False, "message": f"recordstore antwortete mit {response.status}."}
        self._recent_plays.pop(pid, None)
        self._count_locally(rid, -1)
        return {"ok": True, "message": ""}

    def _count_locally(self, rid: int, step: int) -> None:
        with self._lock:  # Zähler geändert: nächster Abruf holt neu
            self._last_result = None
            if self._good is not None:
                self._good = [{**r, "plays": max(0, r["plays"] + step)} if r["id"] == rid else r
                              for r in self._good]

    # ---- Cover ----------------------------------------------------------------

    def cover(self, rid: int, large: bool) -> bytes | None:
        """JPEG des Covers oder ``None`` (kein Cover, recordstore weg)."""
        if not self.url:
            return None
        cached = self.cover_dir / f"{rid}-l.jpg"
        if large:
            try:
                return cached.read_bytes()
            except OSError:  # nicht gecacht, oder gerade von _prune entfernt
                pass
        if self._monotonic() < self._down_until:
            return None
        source = f"{self.url}/covers/{rid}.jpg" if large else f"{self.url}/covers/{rid}-s.jpg"
        try:
            response = self._http.get(source, timeout=float(self._config.recordstore.timeout_seconds),
                                      max_bytes=MAX_COVER_BYTES, retry=False)
        except (HttpError, OSError) as exc:
            LOGGER.info("recordstore: Cover %s nicht ladbar: %s", rid, exc)
            self._down_until = self._monotonic() + DOWN_SECONDS
            return None
        if not response.ok or not response.body:
            return None
        if not large:
            return response.body
        try:
            data = _shrink(response.body, LARGE_PX)
        except Exception as exc:  # kaputtes Bild: nicht cachen, nichts zeigen
            LOGGER.info("recordstore: Cover %s nicht lesbar: %s", rid, exc)
            return None
        with self._cover_lock:
            self.cover_dir.mkdir(parents=True, exist_ok=True)
            tmp = cached.with_suffix(".tmp")
            tmp.write_bytes(data)
            tmp.replace(cached)
            self._prune()
        return data

    def _prune(self) -> None:
        files = sorted(self.cover_dir.glob("*-l.jpg"), key=lambda p: p.stat().st_mtime)
        for old in files[:-MAX_CACHED_COVERS]:
            old.unlink(missing_ok=True)

    # ---- Hilfen -------------------------------------------------------------

    def _stamp(self) -> str:
        return self._utcnow().isoformat(timespec="seconds")

    @staticmethod
    def _result(status: str, data: Any, updated_at: str | None, message: str = "") -> dict[str, Any]:
        return {"status": status, "updated_at": updated_at, "message": message, "data": data}


def _fold(text: str) -> str:
    """Grob wie ``Intl.Collator`` der recordstore-Wand: „Ärzte“ bei A,
    Satzzeichen („+ ärzte“) zählen nicht."""
    plain = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in plain if c.isalnum() or c == " ").strip()


def _letter(record: dict[str, Any]) -> str:
    """Sprungbuchstabe: erster Buchstabe des Sortiernamens, Ziffern und Rest „#“."""
    first = _fold(record.get("sort") or record["artist"])[:1]
    return first.upper() if "a" <= first <= "z" else "#"


def _added_utc(record: dict[str, Any]) -> datetime | None:
    try:
        stamp = datetime.fromisoformat(record["added"] or "")
    except ValueError:
        return None
    return stamp.astimezone(timezone.utc) if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)


def _artist_key(record: dict[str, Any]) -> tuple:
    # „#“ (Ziffern, Ø, Kyrillisch …) als ein Block vorne, damit der Sprung alle findet.
    return (_letter(record) != "#", _fold(record.get("sort") or record["artist"]), record["year"] or 9999, _fold(record["title"]), record["id"])


def _shrink(body: bytes, size: int) -> bytes:
    from PIL import Image, ImageOps

    with Image.open(io.BytesIO(body)) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        image.thumbnail((size, size))
        out = io.BytesIO()
        image.save(out, "JPEG", quality=86, optimize=True)
        return out.getvalue()

