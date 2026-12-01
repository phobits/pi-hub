from __future__ import annotations

import io
import random
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from flask import Flask
from PIL import Image

from smart_display.config import RecordstoreConfig, load_config
from smart_display.http_client import HttpError
from smart_display.providers.recordstore import (
    CACHE_TTL_SECONDS,
    LARGE_PX,
    STALE_MAX_AGE_SECONDS,
    UNDO_SECONDS,
    RecordstoreProvider,
)
from smart_display.web.routes import create_blueprint
from tests._support import FakeClock, FakeHttpClient, make_app_config, make_blueprint_app, make_state_store

BASE = "http://192.168.178.199:8095"
LIST = f"{BASE}/api/records"

# Form wie recordstores /api/records (gekürzt auf die gelesenen Felder).
RECORDS = [
    {"id": 1, "artist": "Grossstadtgeflüster", "title": "Das Über-Icke", "year": 2024, "color": "#c8e64a",
     "cover": True, "added": "2026-11-20T10:00:00+01:00", "plays": 3},
    {"id": 2, "artist": "Delay", "title": "Fünf", "year": None, "color": "nope", "cover": False,
     "added": "2026-11-28T10:00:00+01:00", "plays": 0},
    {"id": 3, "artist": "A", "title": "B", "year": 1977, "color": None, "cover": True,
     "added": "2026-10-01T10:00:00+01:00", "plays": 0},
    {"id": True, "artist": "kaputt"},
    "junk",
]


def _jpeg(size: int) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (size, size), (200, 40, 40)).save(out, "JPEG")
    return out.getvalue()


class RecordstoreProviderTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.clock = FakeClock()
        self.http = FakeHttpClient()
        base = make_app_config(Path(self._tmp.name))
        self.config = replace(base, recordstore=RecordstoreConfig(url=BASE + "/", timeout_seconds=3))

    def _provider(self, config=None) -> RecordstoreProvider:
        return RecordstoreProvider(
            config or self.config,
            http_client=self.http,
            monotonic=self.clock.monotonic,
            utcnow=self.clock.now,
            rng=random.Random(1),
        )

    def test_view_counts_newest_first_and_drops_junk(self) -> None:
        self.http.add_response("GET", LIST, body=RECORDS)
        result = self._provider().status()
        self.assertEqual(result["status"], "ok")
        data = result["data"]
        self.assertEqual(data["count"], 3)
        self.assertEqual([r["id"] for r in data["recent"]], [2, 1, 3])  # RECENT = 4, nur 3 gültige
        self.assertIsNone(data["recent"][0]["color"])  # „nope“ ist keine Farbe
        self.assertIn(data["pick"]["id"], {1, 2, 3})

    def test_cached_within_ttl_then_stale_then_error(self) -> None:
        provider = self._provider()
        self.http.add_response("GET", LIST, body=RECORDS)
        provider.status()
        self.http.add_error("GET", LIST, HttpError("weg"))
        self.clock.advance(CACHE_TTL_SECONDS - 1)
        self.assertEqual(provider.status()["status"], "ok")
        self.clock.advance(2)
        stale = provider.status()
        self.assertEqual(stale["status"], "stale")
        self.assertEqual(stale["data"]["count"], 3)
        self.clock.advance(STALE_MAX_AGE_SECONDS)
        gone = provider.status()
        self.assertEqual(gone["status"], "error")
        self.assertIsNone(gone["data"])
        self.assertIsNotNone(gone["updated_at"])  # „zuletzt …“

    def test_not_a_list_is_an_error(self) -> None:
        self.http.add_response("GET", LIST, body={"error": "x"})
        self.assertEqual(self._provider().status()["status"], "error")

    def test_pick_avoids_current_and_prefers_rarely_played(self) -> None:
        self.http.add_response("GET", LIST, body=RECORDS)
        provider = self._provider()
        provider.status()
        picks = [provider.pick(exclude=2)["id"] for _ in range(400)]
        self.assertNotIn(2, picks)
        self.assertGreater(picks.count(3), picks.count(1))  # 0× vor 3× aufgelegt

    def test_play_posts_and_counts_locally(self) -> None:
        self.http.add_response("GET", LIST, body=RECORDS)
        self.http.add_response("POST", f"{BASE}/api/records/1/plays", status=201, body={"id": 7})
        provider = self._provider()
        provider.status()
        self.assertEqual(provider.play(1), {"ok": True, "message": "", "play_id": 7})
        # sofort im Vorschlags-Pool gezählt, und der nächste Abruf holt neu (Zähler geändert)
        self.assertEqual(next(r for r in provider._good if r["id"] == 1)["plays"], 4)
        gets = sum(1 for c in self.http.calls if c.method == "GET")
        provider.status()
        self.assertEqual(sum(1 for c in self.http.calls if c.method == "GET"), gets + 1)
        self.http.add_response("POST", f"{BASE}/api/records/9/plays", status=404, body={"error": "x"})
        self.assertFalse(provider.play(9)["ok"])
        self.http.add_error("POST", f"{BASE}/api/records/5/plays", HttpError("weg"))
        self.assertEqual(provider.play(5)["message"], "recordstore nicht erreichbar.")

    def test_large_cover_is_shrunk_and_cached(self) -> None:
        self.http.add_response("GET", f"{BASE}/covers/1.jpg", body=_jpeg(1200))
        provider = self._provider()
        data = provider.cover(1, large=True)
        with Image.open(io.BytesIO(data)) as image:
            self.assertEqual(image.size, (LARGE_PX, LARGE_PX))
        self.http.add_error("GET", f"{BASE}/covers/1.jpg", HttpError("weg"))
        self.assertEqual(provider.cover(1, large=True), data)  # aus dem Cache

    def test_small_cover_passes_through_and_failures_are_none(self) -> None:
        small = _jpeg(320)
        self.http.add_response("GET", f"{BASE}/covers/1-s.jpg", body=small)
        self.http.add_response("GET", f"{BASE}/covers/2-s.jpg", status=404, body=b"")
        self.http.add_response("GET", f"{BASE}/covers/3.jpg", body=b"kein bild")
        provider = self._provider()
        self.assertEqual(provider.cover(1, large=False), small)
        self.assertIsNone(provider.cover(2, large=False))
        self.assertIsNone(provider.cover(3, large=True))

    def test_disabled_without_url_and_demo_without_network(self) -> None:
        base = make_app_config(Path(self._tmp.name))
        self.assertEqual(self._provider(base).status()["status"], "disabled")
        demo = replace(base, app=replace(base.app, demo_mode=True))
        provider = self._provider(demo)
        result = provider.status()
        self.assertEqual(result["status"], "ok")
        self.assertGreater(result["data"]["count"], 4)
        self.assertTrue(provider.play(result["data"]["pick"]["id"])["ok"])
        self.assertEqual(self.http.calls, [])


class _StubRecords:
    enabled = True

    def __init__(self) -> None:
        self.played: list[int] = []

    def status(self):
        return {"status": "ok", "updated_at": None, "message": "", "data": {"count": 1}}

    def pick(self, exclude=None):
        return {"id": 5, "not": exclude}

    def play(self, rid):
        self.played.append(rid)
        return {"ok": rid != 9, "message": ""}

    def cover(self, rid, large):
        return b"jpeg" if rid == 1 else None


class RecordsRouteTest(unittest.TestCase):
    def _client(self, services_extra):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app = Flask(__name__)
        app.extensions["smart_display"] = {
            "config": make_app_config(Path(tmp.name)),
            "state_store": make_state_store(Path(tmp.name)),
            **services_extra,
        }
        app.register_blueprint(create_blueprint())
        return app.test_client()

    def test_routes(self) -> None:
        stub = _StubRecords()
        client = self._client({"recordstore": stub})
        local = {"REMOTE_ADDR": "127.0.0.1"}
        self.assertEqual(client.get("/api/records", environ_overrides=local).get_json()["data"], {"count": 1})
        self.assertEqual(client.get("/api/records/pick?not=3", environ_overrides=local).get_json()["pick"],
                         {"id": 5, "not": 3})
        self.assertEqual(client.post("/api/records/4/played", environ_overrides=local).status_code, 200)
        self.assertEqual(client.post("/api/records/9/played", environ_overrides=local).status_code, 502)
        self.assertEqual(stub.played, [4, 9])
        cover = client.get("/media/records/1.jpg?size=l", environ_overrides=local)
        self.assertEqual((cover.status_code, cover.mimetype, cover.data), (200, "image/jpeg", b"jpeg"))
        self.assertEqual(client.get("/media/records/2.jpg", environ_overrides=local).status_code, 404)

    def test_routes_are_local_only(self) -> None:
        stub = _StubRecords()
        client = self._client({"recordstore": stub})
        remote = {"REMOTE_ADDR": "192.168.178.40"}
        self.assertEqual(client.get("/api/records", environ_overrides=remote).status_code, 403)
        self.assertEqual(client.post("/api/records/4/played", environ_overrides=remote).status_code, 403)
        self.assertEqual(stub.played, [])

    def test_without_provider(self) -> None:
        client = self._client({})
        local = {"REMOTE_ADDR": "127.0.0.1"}
        self.assertEqual(client.get("/api/records", environ_overrides=local).get_json()["status"], "disabled")
        self.assertEqual(client.post("/api/records/4/played", environ_overrides=local).status_code, 404)
        disabled = _StubRecords()
        disabled.enabled = False
        off = self._client({"recordstore": disabled})
        self.assertEqual(off.post("/api/records/4/played", environ_overrides=local).status_code, 404)
        self.assertEqual(disabled.played, [])

    def test_page_tells_the_frontend_whether_the_screen_exists(self) -> None:
        for services, expected in (({}, False), ({"recordstore": _StubRecords()}, True)):
            with self.subTest(expected=expected):
                tmp = tempfile.TemporaryDirectory()
                self.addCleanup(tmp.cleanup)
                app = make_blueprint_app(Path(tmp.name))
                app.extensions["smart_display"].update(services)
                html = app.test_client().get("/").get_data(as_text=True)
                self.assertIn(f'"records_enabled": {"true" if expected else "false"}', html)


class RecordstoreConfigTest(unittest.TestCase):
    def test_env_and_broken_timeout(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "config").mkdir()
            (root / "config" / "default.yaml").write_text("{}", encoding="utf-8")
            self.assertEqual(load_config(env={}, dotenv_path=None, root_dir=root).recordstore, RecordstoreConfig())
            config = load_config(env={"RECORDSTORE_URL": f" {BASE} ", "RECORDSTORE_TIMEOUT_SECONDS": "5"},
                                 dotenv_path=None, root_dir=root)
            self.assertEqual(config.recordstore, RecordstoreConfig(url=BASE, timeout_seconds=5))
            for raw in ("", "bald", "0"):
                broken = load_config(env={"RECORDSTORE_TIMEOUT_SECONDS": raw}, dotenv_path=None, root_dir=root)
                self.assertEqual(broken.recordstore.timeout_seconds, 3)


if __name__ == "__main__":
    unittest.main()


class RecordstoreReviewFixesTest(RecordstoreProviderTest):
    """Doppelzählung, toter pi5, stabiler Vorschlag (Review vor v0.22.0)."""

    def test_play_is_sent_exactly_once(self) -> None:
        self.http.add_response("POST", f"{BASE}/api/records/1/plays", status=201, body={"id": 7})
        self._provider().play(1)
        self.assertIs(self.http.last_retry, False)

    def test_pick_is_stable_until_the_next_fetch(self) -> None:
        self.http.add_response("GET", LIST, body=RECORDS)
        provider = self._provider()
        picks = {provider.status()["data"]["pick"]["id"] for _ in range(30)}
        self.assertEqual(len(picks), 1)

    def test_dead_pi5_is_not_asked_again_for_a_minute(self) -> None:
        self.http.add_error("GET", f"{BASE}/covers/1-s.jpg", HttpError("timeout"))
        provider = self._provider()
        self.assertIsNone(provider.cover(1, large=False))
        calls = len(self.http.calls)
        self.assertIsNone(provider.cover(2, large=False))  # gar nicht erst gefragt
        self.assertEqual(provider.status()["status"], "error")
        self.assertEqual(len(self.http.calls), calls)
        self.clock.advance(61)
        self.http.add_response("GET", LIST, body=RECORDS)
        self.assertEqual(provider.status()["status"], "ok")

    def test_unplay_deletes_exactly_that_play_once(self) -> None:
        self.http.add_response("GET", LIST, body=RECORDS)
        self.http.add_response("POST", f"{BASE}/api/records/1/plays", status=201, body={"id": 7})
        self.http.add_response("DELETE", f"{BASE}/api/plays/7", status=204)
        provider = self._provider()
        provider.status()
        provider.play(1)
        self.assertEqual(provider.unplay(1, 7), {"ok": True, "message": ""})
        self.assertIs(self.http.last_retry, False)
        self.assertEqual(next(r for r in provider._good if r["id"] == 1)["plays"], 3)
        self.assertTrue(provider.unplay(1, 7)["gone"])  # nur einmal

    def test_unplay_only_own_fresh_plays_of_that_record(self) -> None:
        self.http.add_response("POST", f"{BASE}/api/records/1/plays", status=201, body={"id": 7})
        provider = self._provider()
        self.assertTrue(provider.unplay(1, 123)["gone"])  # nie selbst angelegt
        provider.play(1)
        self.assertTrue(provider.unplay(2, 7)["gone"])  # andere Platte
        self.clock.advance(UNDO_SECONDS + 1)
        self.assertTrue(provider.unplay(1, 7)["gone"])  # zu spät
        self.assertFalse(any(c.method == "DELETE" for c in self.http.calls))

    def test_unplay_already_deleted_and_network_error(self) -> None:
        self.http.add_response("GET", LIST, body=RECORDS)
        self.http.queue("POST", f"{BASE}/api/records/1/plays", status=201, body={"id": 8})
        self.http.queue("POST", f"{BASE}/api/records/1/plays", status=201, body={"id": 9})
        self.http.add_response("DELETE", f"{BASE}/api/plays/8", status=404)
        self.http.add_error("DELETE", f"{BASE}/api/plays/9", HttpError("weg"))
        provider = self._provider()
        provider.status()
        provider.play(1)
        provider.play(1)
        gone = provider.unplay(1, 8)
        self.assertEqual((gone["ok"], gone["gone"]), (False, True))
        self.assertEqual(next(r for r in provider._good if r["id"] == 1)["plays"], 4)
        self.assertEqual(provider.unplay(1, 9)["message"], "recordstore nicht erreichbar.")
        self.assertEqual(next(r for r in provider._good if r["id"] == 1)["plays"], 4)

    def test_play_without_id_in_answer(self) -> None:
        self.http.add_response("POST", f"{BASE}/api/records/1/plays", status=201, body="kein json")
        self.assertEqual(self._provider().play(1)["play_id"], None)

    def test_demo_play_and_unplay(self) -> None:
        base = make_app_config(Path(self._tmp.name))
        provider = self._provider(replace(base, app=replace(base.app, demo_mode=True)))
        first = provider.play(9000007)["play_id"]
        second = provider.play(9000001)["play_id"]
        self.assertFalse(provider.unplay(9000001, first)["ok"])  # falsche Platte
        self.assertTrue(provider.unplay(9000007, first)["ok"])
        self.assertFalse(provider.unplay(9000007, first)["ok"])  # schon weg
        third = provider.play(9000002)["play_id"]
        self.assertNotIn(third, (first, second))  # IDs nie doppelt
        self.assertTrue(provider.unplay(9000001, second)["ok"])

    def test_demo_pick_knows_new_plays(self) -> None:
        base = make_app_config(Path(self._tmp.name))
        provider = self._provider(replace(base, app=replace(base.app, demo_mode=True)))
        provider.play(9000007)
        lumen = [p for p in (provider.pick() for _ in range(300)) if p["id"] == 9000007]
        self.assertTrue(lumen and lumen[0]["plays"] == 1)


class RecordsBrowseTest(RecordstoreProviderTest):
    """Durchblättern: der Server sortiert und liefert genau eine Seite."""

    def _many(self, n: int) -> list[dict]:
        return [{"id": i, "artist": f"Band {i:03d}", "title": "X", "year": 2000, "cover": True,
                 "added": f"2026-01-01T00:00:{i % 60:02d}+00:00" if i % 2 else None, "plays": 0}
                for i in range(1, n + 1)]

    def test_pages_of_eighteen_clamped(self) -> None:
        self.http.add_response("GET", LIST, body=self._many(40))
        provider = self._provider()
        first = provider.browse(1, "artist")
        self.assertEqual((first["count"], first["pages"], len(first["records"])), (40, 3, 18))
        self.assertEqual(first["records"][0]["id"], 1)
        last = provider.browse(99, "artist")
        self.assertEqual((last["page"], [r["id"] for r in last["records"]]), (3, [37, 38, 39, 40]))
        self.assertEqual(provider.browse(-5, "bogus")["page"], 1)
        self.assertEqual(provider.browse(-5, "bogus")["order"], "artist")
        self.assertEqual(len(self.http.calls), 1)  # Blättern fragt den pi5 nicht erneut

    def test_artist_sort_uses_discogs_sort_name(self) -> None:
        body = [
            {"id": 1, "artist": "The Beatles", "artist_sort": "Beatles, The", "title": "Abbey Road", "cover": True},
            {"id": 2, "artist": "abba", "title": "Gold", "cover": True},
            {"id": 3, "artist": "Cream", "title": "Fresh", "cover": True},
            {"id": 4, "artist": "Die + Ärzte", "artist_sort": "+ ärzte", "title": "Debil", "cover": True},
        ]
        self.http.add_response("GET", LIST, body=body)
        page = self._provider().browse(1, "artist")
        self.assertEqual([r["id"] for r in page["records"]], [2, 4, 1, 3])

    def test_letter_jumps_to_its_page(self) -> None:
        body = self._many(40) + [
            {"id": 100, "artist": "Zappa", "title": "Z", "cover": True},
            {"id": 101, "artist": "Die + Ärzte", "artist_sort": "+ ärzte", "title": "Debil", "cover": True},
            {"id": 102, "artist": "2Pac", "title": "X", "cover": True},
        ]
        self.http.add_response("GET", LIST, body=body)
        provider = self._provider()
        page = provider.browse(1, "artist", "Z")
        self.assertEqual((page["page"], page["records"][-1]["id"]), (3, 100))
        self.assertEqual(page["records"][page["mark"]]["id"], 100)
        self.assertIsNone(provider.browse(1, "artist")["mark"])
        self.assertEqual(page["letters"], ["#", "A", "B", "Z"])  # „+ ärzte“ zählt unter A
        self.assertEqual(provider.browse(2, "artist", "Q")["page"], 2)  # kein Q: Seite bleibt
        self.assertEqual(provider.browse(1, "added", "Z")["letters"], [])

    def test_newest_compares_in_utc_and_hash_group_is_one_block(self) -> None:
        body = [
            # 10:30-08:00 = 18:30 UTC ist neuer als 19:00+02:00 = 17:00 UTC
            {"id": 1, "artist": "B", "title": "x", "added": "2026-03-29T19:00:00+02:00", "cover": True},
            {"id": 2, "artist": "A", "title": "x", "added": "2026-03-29T10:30:00-08:00", "cover": True},
            {"id": 3, "artist": "C", "title": "x", "added": "kaputt", "cover": True},
            {"id": 4, "artist": "Øystein", "title": "x", "cover": True},
            {"id": 5, "artist": "2Pac", "title": "x", "cover": True},
        ]
        self.http.add_response("GET", LIST, body=body)
        provider = self._provider()
        self.assertEqual([r["id"] for r in provider.browse(1, "added")["records"]], [2, 1, 5, 4, 3])
        self.assertEqual([r["id"] for r in provider.browse(1, "artist")["records"]], [5, 4, 2, 1, 3])

    def test_sorted_list_is_reused_until_reload(self) -> None:
        self.http.add_response("GET", LIST, body=RECORDS)
        provider = self._provider()
        provider.browse(1, "artist")
        cached = provider._browse_cache["artist"][1]
        provider.browse(1, "artist")
        self.assertIs(provider._browse_cache["artist"][1], cached)
        provider._good = list(provider._good)  # neu geladen
        provider.browse(1, "artist")
        self.assertIsNot(provider._browse_cache["artist"][1], cached)

    def test_newest_first_then_undated(self) -> None:
        self.http.add_response("GET", LIST, body=RECORDS)
        page = self._provider().browse(1, "added")
        self.assertEqual([r["id"] for r in page["records"]], [2, 1, 3])

    def test_unreachable_is_none_and_demo_works(self) -> None:
        self.http.add_error("GET", LIST, HttpError("weg"))
        self.assertIsNone(self._provider().browse(1, "artist"))
        demo = replace(self.config, recordstore=RecordstoreConfig(url="", timeout_seconds=3),
                       app=replace(self.config.app, demo_mode=True))
        self.assertEqual(self._provider(demo).browse(1, "artist")["count"], 9)


class RecordsBrowseRouteTest(RecordsRouteTest):
    def test_undo_route(self) -> None:
        stub = _StubRecords()
        stub.unplay = lambda rid, pid: ({"ok": False, "gone": True, "message": ""} if pid == 8
                                        else {"ok": pid != 9, "message": "", "rid": rid})
        client = self._client({"recordstore": stub})
        local = {"REMOTE_ADDR": "127.0.0.1"}
        ok = client.post("/api/records/4/plays/7/undo", environ_overrides=local)
        self.assertEqual((ok.status_code, ok.get_json()["rid"]), (200, 4))
        self.assertEqual(client.post("/api/records/4/plays/9/undo", environ_overrides=local).status_code, 502)
        self.assertEqual(client.post("/api/records/4/plays/8/undo", environ_overrides=local).status_code, 410)
        self.assertEqual(client.post("/api/records/4/plays/7/undo",
                                     environ_overrides={"REMOTE_ADDR": "10.0.0.9"}).status_code, 403)
        self.assertEqual(self._client({}).post("/api/records/4/plays/7/undo", environ_overrides=local).status_code, 404)

    def test_browse_route(self) -> None:
        stub = _StubRecords()
        stub.browse = lambda page, order, letter=None: None if page == 7 else {"page": page, "order": order,
                                                                                 "letter": letter, "pages": 1,
                                                                    "count": 0, "records": []}
        client = self._client({"recordstore": stub})
        local = {"REMOTE_ADDR": "127.0.0.1"}
        ok = client.get("/api/records/browse?page=2&order=added", environ_overrides=local).get_json()
        self.assertEqual((ok["ok"], ok["page"], ok["order"], ok["letter"]), (True, 2, "added", None))
        jump = client.get("/api/records/browse?letter=K", environ_overrides=local).get_json()
        self.assertEqual(jump["letter"], "K")
        self.assertEqual(client.get("/api/records/browse?page=7", environ_overrides=local).status_code, 502)
        self.assertEqual(client.get("/api/records/browse", environ_overrides={"REMOTE_ADDR": "10.0.0.9"}).status_code, 403)
        self.assertEqual(self._client({}).get("/api/records/browse", environ_overrides=local).status_code, 404)
