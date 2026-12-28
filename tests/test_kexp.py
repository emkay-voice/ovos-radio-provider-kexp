"""KEXP's week, seen from anywhere."""
import json
import datetime
from zoneinfo import ZoneInfo

import pytest
from ovos_radio_provider_kexp import KEXPProvider
from ovos_media_provider_radio.provider import fits

LANGS = ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def at(zone, *when):
    return int(datetime.datetime(*when, tzinfo=ZoneInfo(zone)).timestamp())


def slot(weekday, start, end, name, **more):
    return {"weekday": weekday, "start_time": start, "end_time": end, "program_name": name, "host_names": [], "program_tags": "", **more}


SLOTS = [slot(3, "07:00:00", "10:00:00", "The Morning Show", host_names=["John", "Eva"], program_tags="Rock,Eclectic"),
         slot(3, "22:00:00", "01:00:00", "Late"), slot(4, "01:00:00", "05:00:00", "Night"),
         slot(4, "01:00:00", "05:00:00", "Old", end_date="2025-01-01"), slot(4, "01:00:00", "05:00:00", "Not yet", start_date="2027-06-01")]


def test_a_week():
    p = KEXPProvider()
    p.get = lambda address: json.dumps({"results": SLOTS})
    start = at("America/Los_Angeles", 2026, 12, 31)        # a Thursday: Wednesday's late show is still on
    late, night, morning, *_ = p.programmes(start, start + 7 * 86400, ["kexp"])["kexp"]
    assert (late.title, late.start, late.end) == ("Late", start - 7200, start + 3600)
    assert (night.title, night.start, night.end) == ("Night", start + 3600, start + 5 * 3600)
    assert (morning.title, morning.about) == ("The Morning Show", "John, Eva – Rock, Eclectic")
    p.get = lambda address: '{"results": []}'
    with pytest.raises(ValueError):
        p.programmes(start, start + 86400, ["kexp"])


def test_it_is_off_until_its_terms_are_read():
    assert sorted(KEXPProvider.terms) == LANGS and all("kexp.org" in t for t in KEXPProvider.terms.values())


def test_its_stations_can_be_used():
    stations = KEXPProvider().stations("da-DK", "DK")
    assert stations and all(not fits(s) and s.url.startswith("https://") and s.site.startswith("https://") for s in stations)
    assert any(s.main for s in stations) and KEXPProvider.browser is True
