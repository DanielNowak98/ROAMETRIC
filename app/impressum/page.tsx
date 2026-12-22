import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import Link from '../link';
import { anbieter, impressumVollstaendig } from '../data';
import { LegalPage, Placeholder } from '../legal-page';

export const metadata: Metadata = { title: 'Impressum', robots: { index: true, follow: true } };

/** Zeigt einen Wert oder einen deutlich markierten Platzhalter. */
function Feld({ value, label }: { value: string; label: string }): ReactNode {
  return value ? value : <mark className="legal-missing">[{label}]</mark>;
}

export default function Impressum() {
  const a = anbieter;
  return <LegalPage path="/impressum" eyebrow="RECHTLICHES" title="Impressum" updated={a.stand}>
    {!impressumVollstaendig && <Placeholder>
      Noch nicht vollständig: Markierte Angaben in <code>app/data.ts</code> (<code>anbieter</code>) ausfüllen.
      Sobald alles eingetragen ist, verschwindet dieser Hinweis automatisch. Vor dem Livegang rechtlich prüfen lassen.
    </Placeholder>}

    <h2>Anbieter</h2>
    <p>
      {a.marke}<br/>
      Inhaber: <Feld value={a.inhaber} label="Vor- und Nachname"/><br/>
      <Feld value={a.strasse} label="Straße und Hausnummer"/><br/>
      <Feld value={a.plz} label="PLZ"/> <Feld value={a.ort} label="Ort"/><br/>
      {a.land}
    </p>

    <h2>Kontakt</h2>
    <p>
      E-Mail: <a href={`mailto:${a.email}`}>{a.email}</a><br/>
      {a.telefon && <>Telefon: <a href={`tel:${a.telefon.replace(/[^+\d]/g, '')}`}>{a.telefon}</a><br/></>}
      Anfrageformular: <Link href="/anfrage">roametric.de/anfrage</Link>
    </p>

    <h2>Umsatzsteuer</h2>
    {a.umsatzsteuer === 'ust-id' && <p>Umsatzsteuer-Identifikationsnummer gemäß § 27a Umsatzsteuergesetz: <Feld value={a.ustId} label="USt-IdNr."/></p>}
    {a.umsatzsteuer === 'kleinunternehmer' && <p>Gemäß § 19 UStG wird keine Umsatzsteuer berechnet (Kleinunternehmerregelung).</p>}
    {a.umsatzsteuer === 'offen' && <p><mark className="legal-missing">[Nach der Gewerbeanmeldung ergänzen: USt-IdNr. oder Hinweis auf die Kleinunternehmerregelung nach § 19 UStG]</mark></p>}

    <h2>Verantwortlich für den Inhalt</h2>
    <p><Feld value={a.inhaber} label="Name"/>, Anschrift wie oben.</p>

    <h2>Verbraucherstreitbeilegung</h2>
    <p>Wir sind nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen. Bei Fragen oder Problemen schreib uns einfach direkt an <a href={`mailto:${a.email}`}>{a.email}</a>.</p>

    <h2>Haftung für Inhalte und Links</h2>
    <p>Die Inhalte dieser Website werden mit größter Sorgfalt erstellt. Für die Richtigkeit, Vollständigkeit und Aktualität können wir jedoch keine Gewähr übernehmen. Für Inhalte externer Websites, auf die wir verlinken, sind ausschließlich deren Betreiber verantwortlich. Werden uns Rechtsverletzungen bekannt, entfernen wir die betreffenden Inhalte oder Links umgehend.</p>

    <h2>Urheberrecht und Marken</h2>
    <p>Texte, Renderings, Fotos und Konstruktionen auf dieser Website sind urheberrechtlich geschützt. Eine Verwendung außerhalb der gesetzlichen Grenzen bedarf unserer Zustimmung. ROAMETRIC-Produkte sind kein Originalzubehör der genannten Hersteller. Garmin, Edge, Canyon und weitere genannte Marken gehören ihren jeweiligen Inhabern.</p>
  </LegalPage>;
}
