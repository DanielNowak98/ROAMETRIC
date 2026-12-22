# CLAUDE.md – ROAMETRIC

Leitfaden für Claude (und Menschen), um ROAMETRIC konsequent weiterzuentwickeln.
Lies diese Datei vor jeder Aufgabe. Wenn sich etwas Grundlegendes ändert (Stack, Branches, Deploy, Regeln), aktualisiere sie im selben Commit.

---

## 1. Was ROAMETRIC ist

ROAMETRIC ist ein kleines Label für **funktionale, additiv gefertigte Teile** – Halter, Boxen, Clips und Ersatzteile, die es so nicht zu kaufen gibt.
Gründer: Daniel Nowak (Maschinenbau M.Sc., Projektmanager Additive Fertigung). Alle Teile stammen aus seinen eigenen CAD-Daten.

**Vier Welten** (Kategorien in `app/data.ts`):

| Slug | Name | Stand |
|---|---|---|
| `bjj` | BJJ & Budo | 1 Produkt (Tape-Spender mit MOLLE-Halter) |
| `fahrrad` | Fahrrad | Kernsortiment (Garmin-Halter, Rugged Case, Boxen, Ladestation) |
| `boot` | Boot | Sonnensegel- und Persenning-Teile |
| `van` | Van | noch leer → zeigt „Coming soon“ |

Dazu kommt der Service **Ersatzteile auf Abruf** (`/ersatzteile`), der für alle Kategorien gilt.

**Geschäftsmodell aktuell:** Katalog plus Anfrage. Es gibt keinen Checkout und keine Zahlung. Die Anfrageliste erzeugt eine vorbereitete E-Mail an `hello@roametric.de`, auf dem Server werden keine Daten gespeichert.

---

## 2. Leitplanken (nicht verhandelbar)

1. **Keine erfundenen technischen Daten.** Maße, Gewichte, Kompatibilitäten und Prüfwerte nur aus CAD-Daten, Herstellerangaben oder echten Messungen. Unbekanntes bleibt weg oder wird als „wird ergänzt“ markiert.
2. **Keine erfundenen Preise.** Ohne `price` zeigt die Seite „Preis auf Anfrage“. Preise setzt nur Daniel.
3. **Keine Fake-Bewertungen, -Testimonials oder -Kundenstimmen.**
4. **Markenhinweis bei Fremdmarken.** Bei Garmin-, Canyon- und ähnlichen Produkten immer `GARMIN_HINWEIS` (bzw. sinngemäß) verwenden: kein Originalzubehör, Marken gehören den Inhabern. Keine Herstellerlogos in Bildern.
5. **Rechtstexte** (Impressum, Datenschutz) sind Platzhalter. Vor dem Livegang muss jemand sie rechtlich prüfen. Formulier sie nicht eigenmächtig als „fertig“.
6. **Startseite:** Die **Vier-Welten-Collage mit BJJ** bleibt der Hero, mitsamt den Animationen (`reveal.tsx`). Nicht durch ein anderes Hero-Konzept ersetzen, ohne vorher zu fragen.
7. **Bildrechte:** Nur eigene Renderings oder Fotos und lizenzfreie Bilder mit Nachweis im README (Abschnitt Bildnachweis).

---

## 3. Stimme & Sprache

- Sprache: **Deutsch**, Ansprache **„du“** (wie auf der restlichen Seite).
- Ton: präzise, technisch fundiert, ruhig. Ingenieur statt Marktschreier, also keine Superlative ohne Beleg.
- Produkttexte erklären zuerst das **Problem**, dann die **Lösung**, dann das **Warum der additiven Fertigung** (Material, Geometrie, Passform).
- Kurze Sätze, aktive Verben, Fachbegriffe nur wo nötig (PA12, MJF/SLS, FFF).
- Kein Gendern mit Sonderzeichen. Neutrale Formulierungen bevorzugen.

---

## 4. Tech-Stack

- **Next.js 16 App Router über `vinext`** (Vite-basiert), React 19, Tailwind 4, TypeScript.
- Self-Hosting als reiner Node-Server: `npm run build && npm run start` → Port 3000.
  *Nicht* `vite preview` und kein Cloudflare/Wrangler (alter Stand vor PR #3).
- Node ≥ 22.13.

### Stolperfallen (schon passiert, nicht wiederholen)

- **Links:** Immer die eigene Komponente aus `app/link.tsx` verwenden, **nicht `next/link`**.
- **Client/Server-Grenze:** Aus Dateien mit `'use client'` keine reinen Daten (Arrays, Objekte) exportieren, die Server-Komponenten importieren. Gemeinsame Daten gehören nach `app/data.ts` (Beispiel: `legalLinks`).
- **`<nav>` ist global gestylt bzw. versteckt.** Für Footer-Links, Breadcrumbs u. Ä. ein `<div>` mit Klasse verwenden, kein `<nav>`.
- **Basis-Branch ist `main`** (seit PR #3). `katalog-ohne-shop` und `design/v3-katalog` sind veraltet, nicht mehr darauf aufbauen.

---

## 5. Projektstruktur

```
app/
  data.ts              Produkte, Kategorien, Materialien, legalLinks   ← zentrale Datenquelle
  product-details.ts   Langtexte je Slug (tagline, story, highlights, useCases, specs, inBox, care)
  ui.tsx               ProductCard, Footer, formatPrice
  page.tsx             Startseite (Collage-Hero, Kategorien, Produkte)
  shop/ + shop-client.tsx   Katalog mit Filtern
  produkt/[slug]/      Produktdetail (Galerie, Tabs, Anfrage-Button)
  anfrage/             Anfrageliste → mailto (?thema=ersatzteil für Ersatzteil-Anfragen)
  ersatzteile/         Service-Seite „Ersatzteile auf Abruf“
  coming-soon.tsx      Platzhalter für Kategorien ohne Produkte
  reveal.tsx           Reveal- und Ticker-Animationen
  v3.css               aktuelle Styles (neue Styles hier ergänzen)
  impressum/, datenschutz/, legal-page.tsx
public/assets/products/teile/<slug>.webp   Hauptbild, <slug>-2.webp = 2. Ansicht (Hover/Galerie)
scripts/render-step/   STEP → Rendering ohne CAD-Kernel (Python: numpy, scipy, Pillow)
scripts/ladestation/   parametrisches SDF-Modell der Ladestation → STL
PRODUKT-TODOS.md       Freigabe-Checklisten je Produkt
.github/ISSUE_TEMPLATE/produkt.yml   Issue-Vorlage „Produkt entwickeln“
```

---

## 6. Workflow: Neues Produkt aufnehmen

Halte diese Reihenfolge immer ein:

1. **Issue** mit der Vorlage „Produkt entwickeln“ anlegen bzw. den Abschnitt in `PRODUKT-TODOS.md` ergänzen.
2. **Rendering:** Die STEP-Datei in `scripts/render-step/final.py` eintragen (Datei, zwei Ansichten, Farbe), dann
   `python3 scripts/render-step/final.py <step-ordner> public/assets/products/teile`
   ausführen. Ergebnis sind `<slug>.webp` und `<slug>-2.webp`, gleicher Bildausschnitt und Hintergrund wie die bestehenden Teile.
3. **`app/data.ts`:** Produkt mit `slug`, `name`, `category` (exakt einer der Kategorienamen), `material` (Schlüssel aus `materials`), `desc` (1 Satz), `image`, `images` und optional `badge: 'Neu'` anlegen. **Kein `price`**, solange Daniel keinen nennt.
4. **`app/product-details.ts`:** Eintrag mit allen Feldern von `ProductDetail`. Die Specs stammen aus dem CAD, gerundet auf 0,5 mm. Bei Fremdmarken `GARMIN_HINWEIS` (o. Ä.) aufnehmen.
5. Hat die Kategorie damit ihr erstes Produkt, verschwindet „Coming soon“ automatisch. Bitte prüfen.
6. **Testen** (Abschnitt 8) und dann committen.

Slugs: Kleinbuchstaben, Bindestriche, Umlaute ausgeschrieben (`ruecklichthalter`).

---

## 7. Git & Deploy

- Feature-Branches von `main` abzweigen: `design/…`, `produkt/<slug>`, `fix/…`.
- PRs gegen **`main`**. Ein Thema pro PR, deutsche Commit-Messages im Imperativ/Präsens („Neues Produkt: …“, „Footer: …“).
- Nie direkt auf `main` pushen. Daniel merged selbst.
- **Testserver:** `ubuntutest` (192.168.0.251), App unter `/srv/apps/`, erreichbar auf `http://192.168.0.251:3000/`, läuft als systemd-Dienst mit `npm run start`.
  Der Server soll auf `main` laufen. Update: `git checkout main && git pull && npm ci && npm run build && sudo systemctl restart <dienst>`. Den Dienstnamen gegebenenfalls mit `systemctl list-units | grep -i roametric` prüfen.
  **sudo-Passwörter gibt Daniel selbst ein.** Nicht danach fragen und nicht speichern.

---

## 8. Definition of Done (vor jedem Commit)

- [ ] `npm run build` läuft fehlerfrei, `npm run lint` hat keine neuen Fehler.
- [ ] **User-Flow im Browser** geprüft: Startseite → Collage-Kachel → Kategorie → Produkt → „Zur Anfrage“ → Anfrageliste → Mail-Vorschau.
- [ ] Mobil (≈ 390 px) und Desktop angesehen. Keine abgeschnittenen Texte und keine horizontale Scrollleiste.
- [ ] Alle neuen Bilder laden (keine 404 im Netzwerk-Tab), WebP unter ca. 200 kB.
- [ ] Keine erfundenen Specs oder Preise (Abschnitt 2).
- [ ] `PRODUKT-TODOS.md` bzw. das Issue ist aktualisiert.
- [ ] Bei Strukturänderungen ist diese `CLAUDE.md` angepasst.

---

## 9. Bekannte offene Punkte

- **Rucksack-Spender** ist eigentlich ein **Tape-Spender mit MOLLE-Halter** (CAD: `Tape-Spender/Rucksack-Spender-v2-MOLLE`). Name, `desc` und Detailtext müssen korrigiert werden, eventuell auch der Slug (mit Redirect).
- **Preise** fehlen für alle Produkte („Preis auf Anfrage“).
- **Ladestation:** Position der Halterungsaufnahme auf der Edge-Rückseite und Größe des Garmin-Steckers sind geschätzt. Vor dem Verkauf mit einem Testdruck prüfen (`rail_gap`, `relief_w` in `scripts/ladestation/ladestation.py`).
- **Impressum:** Struktur steht, Daten zentral in `anbieter` (`app/data.ts`). Es fehlen Straße/PLZ und der Steuerstatus (nach Gewerbeanmeldung). Danach rechtlich prüfen lassen.
- **Datenschutz** braucht noch einen echten Text (Generator) und eine rechtliche Prüfung.
- **Van** hat keine Produkte.

---

## 10. Roadmap (Priorität absteigend)

1. Rucksack-Spender korrigieren, Tape-Spender-Varianten ergänzen (Gürtel-Clip, Wand, zwei Rollen).
2. Garmin-Linie ausbauen: Out-Front-Halter und Rugged Case für Edge 540/840, 1040, 1060.
3. Van befüllen: Airline-Rail-/L-Track-Adapter und magnetische Vorhanghalter.
4. Boot: Relingklemmen-Baukasten (22/25/30 mm) mit Modulen.
5. Shop-Mechanik: Echte Preise und, wenn gewünscht, ein Checkout. Vorher die Rechtstexte klären.
6. Später: „Scan & Fit“-Ersatzteilservice, Vereins- und Gym-Editionen, limitierte Farbdrops.

Neue Ideen kommen erst in die Roadmap, wenn es ein CAD-Modell oder eine klare Spezifikation gibt.

---

## 11. Arbeitsweise mit Claude

- Erst lesen, dann ändern: `app/data.ts`, `app/product-details.ts` und die betroffene Seite ansehen, bevor du etwas anlegst.
- Kleine, überprüfbare Schritte. Nach jedem Schritt bauen und im Browser prüfen.
- Daniel lernt am besten **visuell**: Bei Design- oder Strukturfragen Screenshots, Renderings oder Skizzen zeigen statt nur zu beschreiben.
- Browser-Tests bevorzugt in Chrome (Claude in Chrome).
- Bei Unklarheiten zu Maßen, Preisen, Markenrechten oder Design-Grundsatzentscheidungen **fragen statt raten**.
