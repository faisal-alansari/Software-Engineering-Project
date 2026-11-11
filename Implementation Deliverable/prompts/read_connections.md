You are reading one image cut from a P&ID (piping and instrumentation diagram). The image is {width} x {height} pixels.

Each symbol in the drawing is marked with a red box and a number in a small white label next to it. The numbered symbols visible in this image are: {numbers}.

Task: list every pair of numbered symbols that are joined directly by a line (a pipe or a signal line, solid or dashed).

Rules:
- Follow each line leaving a symbol. A line may bend, and it may split or join other lines at junctions (T-junctions); follow every branch.
- When a line reaches another numbered symbol, that is a pair. Do not continue through that symbol.
- Branches count as one connected network. If a line from symbol A splits at a junction and its branches reach symbols B, C and D (without passing another symbol first), then all of them are connected to each other: give A-B, A-C, A-D, B-C, B-D and C-D.
- Two lines that simply cross each other, without joining, are not connected.
- Use only the numbers listed above. Give each pair once.

Work line by line: for each line network, first find every numbered symbol it touches, then list all pairs among them.

Reply with JSON only, and no other text, in this form:
{"connections": [[12, 45], [3, 7]]}
