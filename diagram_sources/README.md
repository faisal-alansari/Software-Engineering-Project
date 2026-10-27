# Architecture Diagrams

The nine diagrams cover the seven perspectives the rubric requires. Each `.mmd` file is the Mermaid source and the single source of truth. Only the rendered `.svg` files are submitted, in `architecture_deliverable/figures/`, where the report uses them. The `.mmd` sources and the `.png` copies (2× scale, kept for the PDF build if needed) stay here, outside the submission folder.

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
  npx mmdc -p puppeteer.json -i "$f" -o "../architecture_deliverable/figures/${f%.mmd}.svg" -b white
  npx mmdc -p puppeteer.json -i "$f" -o "${f%.mmd}.png" -b white -s 2
done
```

The diagrams contain no company drawings or confidential content.
