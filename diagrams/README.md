# Diagrams

Editable sources are in `src/` (PlantUML). Exports are in `export/` (PNG and SVG).

| Diagram | Source | Export | Used in |
| :--- | :--- | :--- | :--- |
| System context | `src/system-context.puml` | `export/system-context.png`, `.svg` | `docs/architecture.md` |
| Component diagram (draft) | `src/component.puml` | `export/component.png`, `.svg` | `docs/architecture.md` |
| Use case diagram | `src/use-cases.puml` | `export/use-cases.png`, `.svg` | `docs/Use-cases.md` |

## How to edit and export

1. Edit the `.puml` file (any text editor, or the PlantUML plugin for VS Code / IntelliJ).
2. Export with PlantUML (needs Java and Graphviz):

```bash
cd diagrams
java -jar plantuml.jar -tpng -o ../export src/*.puml
java -jar plantuml.jar -tsvg -o ../export src/*.puml
```
