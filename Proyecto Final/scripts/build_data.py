"""Genera data/08_fichas_bases_de_datos.md a partir de tres bases de datos:
1) BuildCores OpenDB  2) pc-part-dataset  3) dbgpu (pip install dbgpu).
Uso: python scripts/build_data.py RUTA_BUILDCORES RUTA_PCPARTDATASET
"""
import collections, csv, glob, json, sys
from pathlib import Path
from dbgpu import GPUDatabase

bc, pp = Path(sys.argv[1]), Path(sys.argv[2])
load = lambda c: [json.load(open(f, encoding="utf-8")) for f in glob.glob(str(bc / "open-db" / c / "*.json"))]
rows = lambda n: list(csv.DictReader(open(pp / "data" / "csv" / f"{n}.csv", encoding="utf-8")))
def mode(values):
    values = [v for v in values if v not in (None, "", 0)]
    return collections.Counter(values).most_common(1)[0][0] if values else "sin dato"

out = ["# Fichas obtenidas de las bases de datos", "",
       "Resumen generado automáticamente. Fuentes: BuildCores OpenDB (CC BY-NC-SA 4.0, "
       "https://github.com/buildcores/buildcores-open-db), pc-part-dataset (MIT, "
       "https://github.com/docyx/pc-part-dataset) y dbgpu. Cambios: se agregaron los registros y se toma el valor más frecuente."]

gpus, ppg, third = load("GPU"), rows("video-card"), GPUDatabase.default()
tiers = {"Baja": ["Arc B570", "GeForce RTX 5050"],
         "Media": ["GeForce RTX 5060", "GeForce RTX 5060 Ti", "Arc B580"],
         "Alta": ["Radeon RX 9070", "GeForce RTX 5070", "GeForce RTX 5070 Ti", "Radeon RX 9070 XT"],
         "Ultra": ["GeForce RTX 5080", "GeForce RTX 5090"]}
short = lambda s: (s or "").replace("GeForce ", "").replace("Radeon ", "")
for tier, names in tiers.items():
    out += ["", f"## Tarjetas de video gama {tier} según las bases"]
    for name in names:
        s = [g for g in gpus if short(g.get("chipset")) == short(name)]
        line = (f"{name}: BuildCores registra {len(s)} modelos, memoria {mode(g.get('memory') for g in s)} GB "
                f"{mode(g.get('memory_type') for g in s)}, consumo {mode(g.get('tdp') for g in s)} W, "
                f"largo más frecuente {mode(g.get('length') for g in s)} mm. pc-part-dataset registra "
                f"{sum(short(r['chipset']).startswith(short(name)) for r in ppg)} listados de la familia.")
        try:
            g = third[name]
            line += f" dbgpu indica {g.memory_size_gb:g} GB {g.memory_type} y {g.thermal_design_power_w} W."
        except KeyError:
            line += " dbgpu no tiene este modelo."
        out.append(line)

boards = load("Motherboard")
out += ["", "## Placas madre por chipset según BuildCores"]
for chip in ["AMD A520", "AMD B550", "AMD A620", "AMD B650", "AMD B850", "AMD X870E",
             "Intel H610", "Intel B760", "Intel H810", "Intel B860", "Intel Z890"]:
    s = [b for b in boards if b.get("chipset") == chip]
    types = ", ".join(sorted({b["memory"].get("ram_type") for b in s if b["memory"].get("ram_type")}))
    out.append(f"{chip}: {len(s)} placas, socket {mode(b.get('socket') for b in s)}, memoria {types}.")

for title, cat, key, unit in [("Memoria RAM: velocidades", "RAM", "speed", "MT/s"),
                              ("Fuentes de poder: potencias", "PSU", "wattage", "W"),
                              ("Gabinetes: formatos", "PCCase", "form_factor", "")]:
    count = collections.Counter(x.get(key) for x in load(cat) if x.get(key))
    out += ["", f"## {title} más comunes en BuildCores",
            "; ".join(f"{v} {unit}".strip() + f" ({n} productos)" for v, n in count.most_common(6)) + "."]
out += ["", "## Tamaño de pc-part-dataset por categoría",
        "; ".join(f"{n}: {len(rows(n))} registros" for n in
                  ["video-card", "cpu", "motherboard", "memory", "power-supply", "case"]) + "."]

Path(__file__).resolve().parents[1].joinpath("data/08_fichas_bases_de_datos.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("ficha generada")
