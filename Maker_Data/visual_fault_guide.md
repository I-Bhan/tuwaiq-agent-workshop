# Visual fault guide: text-only RAG reference

This text-only reference is based on the user-provided *Maker Agent Visual Fault Guide* (six cases, pages 1-6). The source PDF's screenshots are intentionally omitted. Source labels below are reproduced from that guide and have not been independently verified. The guide states that screenshot provenance and image licenses have not been verified; do not redistribute the screenshots until the original sources and licenses are checked.

Treat every cause as a possibility. A photo cannot confirm the root cause or replace a printer manufacturer's service procedure. Do not infer hidden faults or report checks the user has not performed.

## Case 01, page 1: over-extrusion and under-extrusion

- **Visible examples:** raised blobs and uneven walls may appear in one example; porous walls and missing material may appear in another.
- **Possible causes:** excessive flow or an unsuitable filament profile; restricted flow, a partial clog, or excessive speed.
- **Ask:** Which filament and flow profile were used? Are gaps present throughout the print?
- **Safe checks:** Review slicer flow settings and the filament profile. Inspect the filament path only when the printer is powered off and cool.
- **Source label in the guide:** MakerWorld (shown in a user-provided screenshot; not independently checked).

## Case 02, page 2: layer shifting

- **Visible example:** an upper section is displaced sideways relative to the base, exposing infill.
- **Possible causes:** belt or pulley issues, a mechanical obstruction, excessive acceleration, or a nozzle collision.
- **Ask:** Did the shift happen suddenly? Was there a collision or unusual noise?
- **Safe checks:** With power disconnected, visually inspect belts and obstructions. Review speed and acceleration settings; do not adjust hardware unless following the printer manual.
- **Source label in the guide:** Geeetech blog (shown in a user-provided screenshot; not independently checked).

## Case 03, page 3: stringing

- **Visible example:** fine strands bridge otherwise intact printed towers.
- **Possible causes:** nozzle temperature, moisture in the filament, or retraction settings.
- **Ask:** What material and temperature were used? Was the filament dried according to its specifications?
- **Safe checks:** Review the material profile and retraction settings; compare with a known-good print.
- **Source label in the guide:** edu3dmod… (truncated in the guide; not independently checked).

## Case 04, page 4: hotend blob

- **Visible example:** colored plastic has accumulated around the toolhead or nozzle area.
- **Possible causes:** plastic leakage at the hotend or a detached print adhering to the nozzle.
- **Ask:** Did the print detach? Were there temperature errors or visible damaged wires? Do not ask the user to touch wiring or a hot component.
- **Safe checks:** Stop printing, disconnect power if safe to do so, and let the printer cool. Do not pull plastic from wiring or use uncontrolled heat. Follow the manufacturer's service guide.
- **Source label in the guide:** Creality Wiki, “Nozzle Leakage Treatment Guide” (the screenshot source and image license have not been verified).

## Case 05, page 5: spaghetti failure

- **Visible example:** tangled filament, incomplete geometry, or stray strands.
- **Possible causes:** loss of adhesion, failed supports, nozzle collision, or printing into unsupported space.
- **Ask:** Did the part detach? Were supports enabled? At which layer did the failure begin?
- **Safe checks:** Review first-layer adhesion, support preview, and print history before restarting.
- **Source label in the guide:** 3dtiskostrava (shown in a user-provided screenshot; not independently checked).

## Case 06, page 6: warping

- **Visible example:** bottom edges curl upward, leaving an uneven base or gaps near the build surface.
- **Possible causes:** thermal contraction, poor bed adhesion, drafts, or unsuitable material settings.
- **Ask:** Which material and bed temperature were used? Did the corners lift during cooling?
- **Safe checks:** Review material-specific bed settings and surface preparation. Inspect the build plate only after it has cooled.
- **Source label in the guide:** Nozzle Doctor (shown in a user-provided screenshot; not independently checked).
