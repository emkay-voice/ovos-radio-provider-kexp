# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""KEXP 90.3 FM Seattle for ovos-media-provider-radio: the station with its shows and their hosts, a week ahead, and the last two weeks' shows.

The week's plan comes from KEXP's own open API (api.kexp.org), which needs no key and which other web pages may read. KEXP's
terms are for personal, noncommercial use, so this provider is off until the user has read them (`terms`).
"""
import datetime
import json
import time
from pathlib import Path
from zoneinfo import ZoneInfo

from ovos_broadcast_guide import sure
from ovos_media_provider_radio.provider import Programme, RadioProvider, Station, fetch

PLAN = "https://api.kexp.org/v2/timeslots/?limit=200"
STREAM = "https://kexp.streamguys1.com/kexp160.aac"        # as in kexp.org's own player
ZONE = ZoneInfo("America/Los_Angeles")
#: the shows there have been, the newest first, and where the recording is that has a moment in it, as kexp.org/archive asks
SHOWS = "https://api.kexp.org/v2/shows/?limit=200&start_time_after={after}"
RECORDING = "https://api.kexp.org/get_streaming_url/?bitrate=256&timestamp={at}&location=1"
#: KEXP keeps its recordings for so many days
KEPT = 14
#: a recording begins a little before the show. A player that knows how begins at the show itself
AT = "#t={seconds}"
#: the recordings are cut by the clock, and a show can begin a little early: so far into it we are sure
SAFELY = datetime.timedelta(minutes=5)


def week(slots, start, end):
    """The week's plan as [Programme] from `start` to `end`. A slot has a weekday (1 is Monday), and runs past midnight when it
    ends before it begins; it holds from start_date to end_date."""
    out = []
    day, last = (datetime.datetime.fromtimestamp(t, ZONE).date() for t in (start - 86400, end))
    while day <= last:
        for s in slots:
            if s["weekday"] != day.isoweekday() or not s.get("program_name") or \
                    str(day) < (s.get("start_date") or "") or str(day) > (s.get("end_date") or "9"):
                continue
            begins, ends = (datetime.time.fromisoformat(s[k]) for k in ("start_time", "end_time"))
            at = int(datetime.datetime.combine(day, begins, ZONE).timestamp())
            to = int(datetime.datetime.combine(day + datetime.timedelta(days=ends <= begins), ends, ZONE).timestamp())
            if to > start and at < end:
                hosts = ", ".join(s.get("host_names") or [])
                kinds = ", ".join(k.strip() for k in (s.get("program_tags") or "").split(",") if k.strip())
                out.append(Programme(at, s["program_name"], to, " – ".join(x for x in (hosts, kinds) if x)))
        day += datetime.timedelta(days=1)
    return sorted(out, key=lambda p: p.start)


class KEXPProvider(RadioProvider):
    name, title = "kexp", "KEXP"
    why = "KEXP's own open API; its terms are for personal, noncommercial use."
    terms = json.loads((Path(__file__).parent / "terms.json").read_text(encoding="utf-8"))
    days, steady = 7, True        # one answer holds the week, and it seldom changes
    get = staticmethod(fetch)

    def stations(self, lang, country):
        return [Station("kexp", "KEXP", "KEXP 90.3 FM Seattle", STREAM, ["k e x p", "kexp seattle"], "https://www.kexp.org")]

    def recordings(self, words, lang, day=None):
        """A show's name, or its host's. There can be twenty of one: only the address of the one asked for is fetched."""
        after = datetime.datetime.fromtimestamp(time.time() - KEPT * 86400, datetime.timezone.utc)
        shows = json.loads(self.get(SHOWS.format(after=f"{after:%Y-%m-%dT%H:%M:%SZ}")))["results"][1:]      # the first is on now
        called = [(max(sure(words, n) for n in (s.get("program_name") or "", *(s.get("host_names") or []))), s) for s in shows]
        best = max((alike for alike, _ in called), default=0)
        rows = [(datetime.datetime.fromisoformat(s["start_time"]).astimezone(ZONE), s) for alike, s in called if best >= 0.7 and alike == best]
        rows.sort(key=lambda r: r[0], reverse=True)
        if day:
            rows.sort(key=lambda r: abs(r[0].date() - day))
        for at, s in rows[:3]:                    # one can be missing
            found = json.loads(self.get(RECORDING.format(at=f"{(at + SAFELY).astimezone(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ}")))
            if found.get("sg-url"):
                begins = max(0, int(found.get("sg-offset") or 0) - int(SAFELY.total_seconds()))
                hosts = ", ".join(s.get("host_names") or [])
                return [Programme(int(at.timestamp()), s["program_name"] + (f" – {hosts}" if hosts else ""), url=found["sg-url"] + (AT.format(seconds=begins) if begins else ""),
                                  day=at.date())]
        return []

    def programmes(self, start, end, stations):
        slots = json.loads(self.get(PLAN))["results"]
        if not slots:
            raise ValueError("KEXP told of no shows")
        return {"kexp": week(slots, start, end + 86400)}        # a day more: what is on once a week is always there
