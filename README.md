# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-radio-provider-kexp/main/icon.png' card_color='#880E4F' width='50' height='50' style='vertical-align:bottom'/> KEXP radio

KEXP 90.3 FM Seattle for
[ovos-media-provider-radio](https://github.com/emkay-voice/ovos-media-provider-radio): the station, and its shows with their hosts, a week
ahead, and recordings of the last two weeks' shows. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

To ask what is on, install [ovos-skill-radio](https://github.com/emkay-voice/ovos-skill-radio) too: the station plays without it.

This is an alpha. It is not made or approved by KEXP.

## Examples

- "What is on KEXP?", "what is on KEXP tomorrow?"
- "When is The Roadhouse on the radio?"
- "Play KEXP"
- "Play the latest episode of The Morning Show", "play The Midday Show from yesterday". The day is Seattle's, and a host's name works too

## How to use it

Install it, and turn it on in the control panel under *Library → Radio → Providers*.

## You turn it on yourself

[KEXP's terms](https://www.kexp.org/terms-and-conditions/) give you a right to use its sites for personal, noncommercial use, and keep all other
rights. The week's plan comes from KEXP's own open API, api.kexp.org, which needs no key.

The provider is off until you have read that and turned it on. It

- reads one answer from KEXP's API with the whole week, at most once a day,
- asks KEXP's API for the last two weeks' shows, and where the recording is, when you ask for a show that has been,
- keeps the programmes on your device, for your own use,
- passes nothing on, and puts nothing on the net again.

The sound comes straight from the station's own address. Whether all this is right for you is yours to judge. This is not legal advice.

## Without the control panel

This provider is turned on in the radio's settings, `~/.config/mycroft/media_providers/radio.json`,
by its name `kexp` in `accepted`. It has no other settings.

First read [KEXP's terms](https://www.kexp.org/terms-and-conditions/) and [You turn it on yourself](#you-turn-it-on-yourself)
above. Turning it on means you have read and accept them:

```json
{
  "accepted": ["kexp"]
}
```

Make the file if it isn't there. If it is, add your line inside its `{ }` and keep the rest. If there already is
an `accepted`, add the name to its list. Restart OpenVoiceOS afterwards. Take the name out of the list to turn it off again.

## In a browser

KEXP lets other web pages read its plan, so it works in Emkay on a phone without an Emkay Home.

## Languages

The shows' names are KEXP's own, mostly in English. The terms are explained in Emkay's 14 languages; everything except English and Danish is machine translated.

## Tags

#radio #radioguide #music #emkay

## Questions and ideas

Ask or share an idea in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-radio-provider-kexp/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen. That is the provider. The shows and their names belong to KEXP.
