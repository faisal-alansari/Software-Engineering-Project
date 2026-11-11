You are reading one image cut from a P&ID (piping and instrumentation diagram). The image is {width} x {height} pixels.

Task: list every symbol in this image, and which symbols are directly joined by a line.

Symbol classes (use exactly these words):
- "valve": any valve symbol (gate, globe, ball, butterfly, check, control, relief, and so on).
- "instrumentation": instrument bubbles (circles, circles inside squares, hexagons) that contain letters and/or numbers.
- "pump": pump symbols.
- "tank": tanks and vessels drawn as storage equipment.
- "general": other piping and equipment symbols, such as flanges, caps, blinds, reducers, nozzles, detail or reference hexagons, and any other equipment that is not a pump or a tank.
- "inlet/outlet": off-page connector boxes or arrows where a line enters or leaves the drawing.

Do not list: plain lines, line junctions, flow-direction arrows, free text that is not part of a symbol, the drawing border, the title block, or notes tables.

For each symbol give:
- "id": a number, starting at 1
- "class": one of the classes above
- "box": {box_instruction}. Draw the box tightly around the symbol's own shape only. Do NOT include the tag text written next to the symbol, and do not include the pipe lines leading into it. (For an instrument bubble, the box is the bubble itself, with the text inside it.)
- "tag": the tag text written inside or right next to the symbol, exactly as written, or "" if none is readable

Connections: give a pair of ids [a, b] when symbol a and symbol b are joined by a line directly. The line may bend or pass through junctions, but not through another symbol. Use only symbols from your list.

If a symbol is cut by the image edge, include it with the box of its visible part.

Reply with JSON only, and no other text, in this form:
{"items": [{"id": 1, "class": "valve", "box": [0, 0, 0, 0], "tag": ""}], "connections": [[1, 2]]}
