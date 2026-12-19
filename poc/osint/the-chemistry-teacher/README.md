# The Chemistry Teacher

- **Category:** OSINT
- **Result:** Solved

## Walkthrough

Part 1 was a dog's name. Part 2 was one photograph of a Taipei street corner, and about forty wrong corners before the right one matched every element in order.

1. Part 1: the dog is Oliang. Flag prefix `AJCCBC{0s1nt_tr4ck3r_`.
2. Part 2 photo clues: yellow-white checkerboard crosswalks, school with banyans and guard booth, tall white finned utility building, long beige balcony apartment behind a fenced grass parking strip, blue two-panel sign, faded cursive shop sign unreadable at native resolution. The post named no street and had zero comments.
3. Reverse-image and geolocation sites only said Taipei/Taichung; every coordinate died on Street View. I mined systematically: institutional buildings near schools and parking, telecom exchanges, libraries, welfare halls, substations, checkerboard-crosswalk pilots. I kept a falsified list of about 40 corners and tested shop names in the portal as I went. All rejected, including Illisa in every casing.
4. Survivor: Wuchang Elementary School, Zhongshan District. Every element matched in order. Zooming the shop behind the blue sign in Street View read BOSCH, a kitchen-appliance store.
5. Submit exact uppercase `BOSCH` (`Bosch` was rejected). Location: Wuchang St & Lane 39, Sec. 3, Minquan E. Rd, Zhongshan, Taipei; 25.0642907, 121.5425583.

## Why it works

Geolocation is elimination with notes. A written falsified list stops re-checking dead corners, and element-by-element matching in sequence is what separates the survivor from forty near-misses.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py` (portal verification: part 1 Oliang, part 2 BOSCH)

## Flag

`AJCCBC{0s1nt_tr4ck3r_ch3m1st_l0c4t3d_72BqhhrIYFEtxSTl}`

## Lesson learned

Forty wrong corners, written down, beat one lucky guess. Also: exact casing matters. BOSCH, not Bosch.
