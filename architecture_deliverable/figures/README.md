# Architecture Diagrams

The nine diagrams cover the seven perspectives the rubric requires. Each `.mmd` file is the Mermaid source and the single source of truth. The `.svg` (used in the report) and `.png` (2× scale) files are rendered from it.

| File (= figure number) | Perspective | Report section |
|---|---|---|
| `01_system_context` | System context | A.1 |
| `02_container_component` | Component / container | B.2 |
| `03_sequence_main` | Sequence: primary use case | C.8 |
| `04_sequence_failures` | Sequence: failure scenarios | C.8 |
| `05_ai_execution` | AI execution | D.3 |
| `06_data_flow` | Data: flows, stores, artifacts | E.2 |
| `07_er_model` | Data: schema (ER) | E.3 |
| `08_deployment` | Deployment | F.1 |
| `09_devops_mlops_lifecycle` | DevOps / MLOps lifecycle | G.2 |

## Rendering

The diagrams are rendered with Mermaid CLI **11.17.0**, using the locally installed Google Chrome (no browser download):

```bash
npm install @mermaid-js/mermaid-cli@11.17.0
echo '{"executablePath":"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","args":["--no-sandbox"]}' > puppeteer.json
for f in *.mmd; do
  npx mmdc -p puppeteer.json -i "$f" -o "${f%.mmd}.svg" -b white
  npx mmdc -p puppeteer.json -i "$f" -o "${f%.mmd}.png" -b white -s 2
done
```

The diagrams contain no company drawings or confidential content.
