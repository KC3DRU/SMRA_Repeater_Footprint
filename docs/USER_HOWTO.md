# SMRA Repeater Map — Plain-Language Club How-To

**Map:** `N3TWT Repeater Propagation Modeling`
**URL:** https://caltopo.com/m/TKCKQ0S#
**Project:** South Mountain Radio Amateurs (SMRA · N3TWT) propagation study — Signal Server 4.0 (KC3DRU's instance)

---

## 1. What the map is and how to open it

This is a shared, web-based map of **estimated radio coverage** from the club's four sites, computed with KC3DRU's Signal Server propagation model. There's no download and no install — you just open it in a browser.

**How to open it:** go to <https://caltopo.com/m/TKCKQ0S#> in a desktop browser.

**What you see on load:** a topographic basemap of south-central Pennsylvania, with the 8-county service area outlined (Adams, Cumberland, Dauphin, Franklin, Juniata, Lancaster, Perry, York) and 4 colored site flags:

- **Lambs Gap** — blue
- **3 Squares Hollow** — orange
- **South Mtn** — red
- **EOC Simplex Tower** — purple

No propagation coverage is shown on load. You only get the basemap, the county lines, and the site flags. Coverage appears only when you turn a propagation layer on.

![Page load: basemap + 8 counties + 4 site flags](images/01-overview.png)

**The four sites:**

| Site | Type | Frequencies | ERP | Tx height |
|---|---|---|---|---|
| Lambs Gap | Repeater | 443 MHz (simulated 440) | 100 W | 140 ft |
| 3 Squares Hollow | Repeater | 146 / 444 MHz (444 simulated 440) | 100 W | 100 ft |
| South Mtn (flagship) | Repeater | 143 / 440 MHz | 100 W | 126 ft |
| EOC 2M Tower | EOC | 146 / 440 MHz | 50 W | 100 ft |

**The seven propagation layers** (one per site × frequency): Lambs Gap 443 · 3 Squares Hollow 146 · 3 Squares Hollow 444 · South Mtn 143 · South Mtn 440 · EOC 146 · EOC 440. Each layer is a single-color stepped ramp: class 0 = weaker (-110..-90 dBm), class 1 = -80..-60 dBm, class 2 = -50..-30 dBm, class 3 = strongest (-20..0 dBm). Anything below -110 dBm isn't shown — it's transparent.

---

## 2. The left sidebar — County Lines and Repeater Locations

The **left panel**, docked at the left edge of the map, holds the layer list, grouped by category. Two groups control what's visible on the map — **County Lines** and **Repeater Locations** — and each group has a checkbox on its header. Both start checked.

**County Lines** — the 8 purple county outlines. Click the **County Lines** header to toggle all of them on or off at once, or click an individual county row to toggle just one.

**Repeater Locations** — the 4 site flags and labels. Click the **Repeater Locations** header to toggle all four at once, or click an individual site row to toggle just that one.

![Left panel: County Lines + Repeater Locations groups, icons](images/02-left-sidebar.png)

---

## 3. The Map Sheets — right panel

The **right panel** holds a section titled **"Map Sheets"**. Top to bottom, it's:

1. **A Map Sheet dropdown** — a list of the propagation layers (3 Squares Hollow 146 MHz, 3 Squares Hollow 444 MHz, EOC on 146 MHz, EOC on 440 MHz, Lambs Gap 443 MHz, South Mtn 143 MHz, South Mtn 440 Mhz, plus a group header). The dropdown picks which layer the active sheet shows.
2. **An opacity slider** — directly under the dropdown, 0 at the left and 100 at the right, with no other visible label. A small numeric textbox next to it mirrors the value (see §4).
3. **A `+ Add Map Sheet` button** — directly under the slider. It shows a badge on its right edge with the number of sheets, and opens a dropdown of the propagation layers for the sheet you want to add.

**What a Map Sheet is:** a Map Sheet is a layer that shows the propagation estimate for a given location and frequency — the smooth coverage shape computed for that site and that band, laid over the basemap so you can see where the signal is strong, weak, or missing. In plain terms, each sheet is one of the seven coverage rasters (a site × a frequency), shown over the map.

**How to use:** set the view you want on the map, open the right side, open the **"+ Add Map Sheet"** dropdown, and pick the layer you want to keep.

![Right panel: Map Sheets section — dropdown + slider + Add button](images/03-map-sheets-panel.png)

---

## 4. Opacity — how to see through the coverage

The **opacity slider** in the Map Sheets section dims the propagation overlay so the basemap and county lines stay readable underneath. It applies to the coverage overlay of the layer selected in the Map Sheet dropdown — it does **not** dim the county lines or the site flags (there's no opacity control for those).

- **High opacity (near 100):** the coverage ramp dominates, and you see the extent of the signal clearly.
- **Low opacity (near 0):** the coverage is faint, and the terrain and county lines show through.

**How to use:** pick a propagation layer in the Map Sheet dropdown, then drag the slider left (less opaque) or right (more opaque), or type a value into the adjacent textbox. A sensible starting point for a 2 m layer is roughly **50%**.

**When it helps:** lowering the opacity lets you keep the geography in view — the contour lines, roads, and county outlines stay visible behind a faint coverage shape, so you can still tell where you are.

![Propagation layer at ~100% opacity](images/04-opacity-high.png)

![Same layer at ~30% opacity](images/05-opacity-low.png)

---

## 5. Zoom to a neighborhood — Twin Hills Neighborhood, Dillsburg PA

**What to type:** `Twin Hills Neighborhood Dillsburg PA` — no coordinates needed.

**How to use:** type it into the **search box** in the top toolbar (placeholder "Enter coordinates or a location name") and press **Enter**. The map centers on the neighborhood — the search box shows the name you typed, and the map's own center readout updates to the neighborhood's location.

![Search box typed with the neighborhood name; map centered on it](images/06-search-zoom.png)

---

## 6. The neighborhood at Twin Hills — plain view, 2 m coverage, 70 cm hole

**Plain view first** — with no propagation layer on the map, you see the basemap, the 8 county lines, and the 4 site flags, centered on the Twin Hills Neighborhood spot.

![Neighborhood at the Twin Hills spot, NO coverage](images/07-neighborhood-plain.png)

**Then 2 m coverage** — activate the **South Mtn 143 MHz** layer (click its row in the left panel, or pick it in the right-panel Map Sheet dropdown), and set the opacity slider to about **70%** so the neighborhood shows through the coverage.

![2 m coverage (South Mtn 143 MHz) over the neighborhood](images/08-2m-coverage.png)

**Then the 70 cm hole** — activate **3 Squares Hollow 444 MHz** (simulated 440 MHz). This layer shows **no coverage** over the neighborhood — the coverage is transparent right at the spot, leaving a visible hole over the spot. In plain terms: no signal from that site and frequency reaches that spot.

![70 cm layer (3 Squares Hollow 444 MHz) showing NO coverage over the neighborhood](images/09-70cm-hole.png)

---

## 7. Try it yourself — checklist

1. Open <https://caltopo.com/m/TKCKQ0S#> in a desktop browser.
2. Make sure **County Lines** and **Repeater Locations** are on in the left panel (they're on by default) — uncheck individual counties or sites to simplify the view.
3. Click the propagation layer you want (e.g. South Mtn 143 MHz) — its coverage loads onto the map.
4. Set the opacity slider (below the Map Sheet dropdown, 0–100, default 100) to about 50–70% so the terrain and county lines show through.
5. Search "Twin Hills Neighborhood Dillsburg PA" in the top search box and press Enter — confirm the map centers on the neighborhood.
6. Activate South Mtn 143 MHz (2 m) — you should see coverage over the neighborhood.
7. Switch to 3 Squares Hollow 444 MHz (70 cm) — you should see a hole (no coverage) over the same spot.
8. Optionally, add one Map Sheet (South Mtn 143 MHz) from the right panel — check where the sheet appears before you rely on it.

*Bottom of document.*
