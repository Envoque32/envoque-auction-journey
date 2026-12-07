# The Auction Guide: the journey

The Ènvoque Auction Guide as a full-width scrolling journey. Stage 2 of 2 (the print replica is a separate repo, envoque-auction-guide).

Concept: your pulse is the scroll. Keep it steady, and by the hammer you are ready. A thin heartbeat line runs along the bottom of the page. Its BPM follows the chapter: quick in the intro, steadier through preparation, one spike at the hammer, slow at the keys. It is decoration only and is labelled "BPM, illustrative".

Live: https://envoque32.github.io/envoque-auction-journey/

Built in stages A to E, each verified and pushed before the next.

* Stage A (live): intro, The meaning, Welcome, Why we are different, What you can expect (printed pp1 to 7).
* Stage B (live): Meet your auction journey (five steps), NSW auction process (ten-stop rail), Auction fundamentals (readiness bar), How to buy at auction (six move buttons), Dealing with agents, vendors, auctioneers (three cards), with pro tips 1 to 5 (printed pp8 to 15).
* Stage C (live): Tools and tips for auction buyers, Buyer myth busters (nine flip cards), Buyer power moves with the tickable Auction-day checklist, Types of auctions (six types, each with its pro tip), with pro tip 6 (printed pp16 to 23).
* Stage D (live): After the hammer falls (the hammer moment), Emotional survival tips (the Breathe ring), Jargon and lingo (a lookup of the forty printed terms with search and first-letter filter, and a bid ladder lit by six auction terms), with pro tips for each (printed pp24 to 31).
* Stage E (this release, complete): the close (printed p32), the printed contents page as a Contents menu (the chapter navigation on phones), a keyboard Tab-order fix for controls in off-screen beats, and a full regression at every width. All 17 PDF pages are now carried.

Every printed word is carried (docs/added-lines.md lists the only lines the journey adds). Printed typos and dashes are corrected on the web only, as logged in the replica repo. Fonts are the licensed Ènvoque WOFF2 files. Text is white or the lightest tint, never black.

## Checks (tools/)

* `copycheck.py` every printed word carried; declared added lines are removed first so they cannot mask a missing word.
* `jaudit.py` every beat at nine widths, 1920 to 320: text inside the page pad, below the header, above the foot row.
* `jintro.py` the intro at nine widths and under reduced motion.
* `jcontrast.py` contrast measured on real pixels with text hidden, every beat, count above zero.
* `jpulse.py` the pulse waveform maths, BPM per chapter, no overshoot, reduced motion, clear of the foot row.
* `jtoys.py` the trio lights in print order with the matching definition; dots; chapter rail.
* `ink.py`, `measure.py` heading widths measured from the font.
* `jchap.py`, `jccontrast.py` layout and contrast for chapters that are not plain beats (the step path, tip drawers, buttons), with collisions between elements.
* `jtoysB1.py` to `jtoysB4.py` Stage B interactive pieces: step path and tip drawer, ten-stop rail, readiness bar, move buttons and card deck, at desktop and phone widths.
* `jtoysC.py` Stage C interactive pieces: nine myth cards, the power-moves bar, the checklist (ticks, ring, keyboard, nothing stored) and the six auction types.
* `jdot.py` the journey chapter marker: the point of light touches no text, sits beside the active numeral, and no rail line runs through the numerals.
* `jtoysD.py` Stage D interactive pieces: the hammer (fires once, from above only, never under reduced motion), the Breathe ring (phases, pulse easing, keyboard, ring geometry at eight widths), the lookup (search and letters against the printed term data) and the bid ladder; lookup layout at five widths.
* `jnav.py` navigation: the Contents menu (sixteen printed entries each land on their chapter; Esc, cross, Tab trap, focus return), the chapter rail including clicks fired together, End, Home and PageDown, deep links, Tab order never reaching an invisible control, the closing link, header fit at nine widths, menu layout and contrast at five widths; `--header` measures header text contrast at every beat.
