# Ladestation für Edge, Uhr & HRM

Parametrisches Modell über Distanzfelder (numpy + scikit-image). Alle Maße stehen oben in `ladestation.py` im Dict `P`.

```bash
python3 scripts/ladestation/ladestation.py ladestation.stl --modell edge540 --res 0.5
```

Modelle: `edge1050`, `edge540` (Tabelle `MODELLE`). Die Tasten an der Unterseite werden über `relief_w` freigestellt.

- `--res`: Rasterweite in mm (0,5 ergibt ca. 780.000 Dreiecke, ~39 MB)
- `--geraete geraete.npz`: zusätzlich symbolische Geräte für Renderings

Gerätemaße nach Herstellerangabe: Edge 1050 60,2 × 118,5 × 16,3 mm, HRM-600-Modul 68,0 × 31,6 × 10,0 mm.
Die Lage der Halterungsaufnahme auf der Edge-Rückseite ist geschätzt — Stützenabstand `rail_gap` am echten Gerät prüfen.
