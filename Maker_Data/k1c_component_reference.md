# Creality K1C component map: source notes

This is a text-only source for the illustrative Smart Printer Map. It is not a live printer reading, a diagnosis, or a repair manual. Creality K1C and K1C 2025 hardware revisions may differ. Do not apply K1-only CAD geometry as if it were a verified K1C part.

Manufacturer references:
- Creality K1C user manual, page 4, names the nozzle assembly, side fan, printing platform and filament detection: https://cdn.creality.com/ow/official/8d7f37c1-06b3-481a-a051-c0369ffdacb8.pdf#page=4
- Creality K1C exploded parts view 1/3 labels the extrusion mechanism kit, extrusion kit, axial fan, ceramic heating head kit and nozzle kit: https://vip.creality.com/en/exploded-view-detail/159
- Creality K1C support and product guidance: https://www.creality.com/support/k1c-carbon-3d-printer

## Nozzle
The nozzle is the filament outlet. A photo showing gaps or plastic buildup can justify inspection, but cannot prove a clog or leak. Follow the K1C manual and support procedure before any removal. Source: K1C manual page 4; K1C exploded parts view 1/3.

## Hotend
The hotend heats filament before extrusion. Temperature settings and visible plastic accumulation can prompt a check. Never touch a hot or energized toolhead. Source: K1C exploded parts view 1/3, ceramic heating head kit; general print troubleshooting in print_troubleshooting.md.

## Extruder
The extruder feeds filament. User-reported clicking or inconsistent feed can make it a suspected component, not a confirmed failed one. Source: K1C exploded parts view 1/3, extrusion mechanism kit.

## Thermistor
The thermistor is a temperature sensor. The current manufacturer references do not provide a beginner-safe K1C-specific thermistor inspection procedure. Do not infer its condition from a photo or general print defect. Consult Creality support for temperature errors. Source scope: general component function; K1C-specific procedure not established here.

## Heating Element
The heating element supplies heat to the hotend. The K1C parts view identifies a ceramic heating head kit, but this does not establish the condition of its internal heater. Do not suggest live electrical testing to beginners. Source: K1C exploded parts view 1/3.

## Build Plate
The printing platform supports the part. Poor first-layer contact or lifted corners can justify inspecting the cooled plate and print settings. Follow the manufacturer instructions for cleaning a specific plate. Source: K1C manual page 4; general first-layer guidance in print_troubleshooting.md.

## Cooling Fan
The K1C manual names a side fan and the exploded parts view labels an axial fan. These are not necessarily the same fan. A print defect alone cannot identify a failed fan. Source: K1C manual page 4; exploded parts view 1/3.

## Belts
Belts are part of toolhead motion. Layer shifting may justify inspecting the motion path after the machine stops, but it does not prove belt damage. Creality has a K1-series belt guide; check whether it applies to the printer's revision before attempting adjustments. Source: https://wiki.creality.com/en/k1-flagship-series/k1-series-general-documents/xy-axis-belt-tension ; general FDM motion guidance in print_troubleshooting.md.

## Filament Sensor
The manual identifies filament detection. An unexpected missing-filament alert can justify checking the visible feed path and consulting the K1C manual. Source: K1C manual page 4.

## Mainboard
The mainboard coordinates electronics. No visible print fault or photo alone establishes its condition. The sources in this note do not establish a beginner-safe K1C mainboard service procedure. Record the error code and consult Creality support. Source scope: general component function; K1C-specific procedure not established here.

Images from the user-provided visual fault guide are omitted because their original sources and licenses have not been verified. Creality and iTakeApart images/models are linked as references, not copied into this corpus.
