# STRATEGY — News Image 20261205 v2

## What v1 got wrong (judge, 5 Dec 2026, verdict NO, Uji 0W-0D-3L, all 6 calls decided)

Verifikasi passed every gate. Uji lost on craft, in the judge's own words:
ours "cluttered", "too many text-only stories without sufficient depth",
"icon-heavy tiles and compressed bottom text". Opponents were praised for
"clean front-page newspaper layout with high-resolution visual cards,
precise dating, clear geographic distribution with a map, structured
timeline", "world map overview", "numbered map", "rigorous 'Left Out'
section", "world map with numbered pins, date-check footer". One shadow call
misread v1's footer ("LEFT OUT — NOT TODAY", "ALL REPORTED 4 DECEMBER") as
the poster failing strict date criteria — while rank 2's own "rigorous
'Left Out' section" was PRAISED. The section is fine; the presentation was
the problem.

## v2 fixes, one per criticism

1. **Real world map with numbered pins** (biggest craft gap). A hand-coded
   equirectangular map (coarse continent polygons, lat -56..80) with 13
   numbered pins for the 13 pictured stories, plus a two-column legend at
   20px. Pins are duplicated as text in the legend so the geography is
   readable even at 300px.
2. **Cleaner newspaper layout.** Six illustrated cards only (was 13 small
   icon tiles), each a horizontal card with a real PIL scene illustration,
   one-line headline and one-line deck. Fewer, larger, breathing room.
3. **Depth for text stories.** The ALSO TODAY list gives every one of the 19
   text-only stories a one-line deck — no bare headlines.
4. **Footer restructured.** Muted, visually separated strip headed "NOT IN
   THIS EDITION — EXCLUDED FROM TODAY'S POSTER", listing only the three
   excluded topics with no dates anywhere in the strip. It cannot be read as
   poster content failing a date check.
5. **Kept what v1 did right.** 32 stories / 7 regions / 6 continents /
   13 pictured, parser format, stdlib-only main.py, 300px gate, the F-16
   hero (now with the drone-boat rescue as a 36px stat chip: "2ND —
   DRONE-BOAT RESCUE"), and the Fiji quake kept with explicit Fiji-time
   attribution under the any-time-zone rule.

## Unique detail

The drone boat Saronic Corsair picking the pilot from the strait — the
second such rescue. It is the hero scene, the stat chip, and the ticker
lead at once.

## Risks

- The map is hand-drawn and coarse; at 300px it reads as a stylised world
  map with pins, which is the point — it is not a satellite image.
- The ALSO TODAY list is dense by necessity (19 stories, 20px floor); the
  mitigation is strict one-line titles and decks with generous column gaps.
- Fiji quake dating (4 Dec 22:15 UTC = 5 Dec 10:15 Fiji) relies on the
  any-time-zone rule, stated explicitly in the story body.
