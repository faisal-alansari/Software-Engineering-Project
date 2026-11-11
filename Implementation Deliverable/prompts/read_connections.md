You are reading one image cut from a P&ID (piping and instrumentation diagram). The image is {width} x {height} pixels.

Each symbol in the drawing is marked with a red box and a number in a small white label next to it. The numbered symbols visible in this image are: {numbers}.

Task: find the line networks between the numbered symbols. A line network is one connected stretch of line (a pipe or a signal line, solid or dashed) together with every numbered symbol it touches.

Rules:
- Follow each line leaving a symbol. A line may bend, and it may split or join other lines at junctions (T-junctions); all branches belong to the same network.
- A network ends at the numbered symbols it reaches. Do not continue through a symbol: the line on its other side is a different network.
- Two lines that simply cross each other, without joining, are different networks.
- A symbol usually belongs to several networks (one on each side where a line leaves it).
- List each network once, as the numbers of all symbols it touches. Only list networks that touch at least two numbered symbols. Use only the numbers listed above.

Reply with JSON only, and no other text, in this form:
{"networks": [[12, 45, 67], [3, 7]]}
