# Handoff — landing Mailift + questionario GHL

**Aggiornato:** 28 luglio 2026
**Deliverable corrente:** `landing/mailift-landing-v5.html` (96,4 KB) + `landing/ghl-survey-mailift.css` (16,5 KB)

---

## 1. Stato in una riga

La landing è pronta e verificata in locale. **Non è pubblicata.** Due azioni bloccanti
sono su Lorenzo (incollare il CSS su GoHighLevel, incollare l'HTML nel funnel), e
l'ordine fra le due conta.

---

## 2. La catena di trasformazione

Cinque patcher deterministici in `tools/`, ognuno legge un file e ne scrive un altro.
Se una sostituzione non trova il suo bersaglio il tool **si ferma con errore** invece di
scrivere un file a metà. Per rigenerare tutto da capo:

```bash
python3 tools/optimize_landing_speed.py  landing/mailift-home-dark.html      landing/mailift-landing-v2.optimized.html
python3 tools/optimize_landing_seo.py    landing/mailift-landing-v2.optimized.html landing/mailift-landing-v2.optimized.html
python3 tools/embed_ghl_form.py          landing/mailift-landing-v2.optimized.html landing/mailift-landing-v2.optimized.html
python3 tools/restructure_landing.py     landing/mailift-landing-v2.optimized.html landing/mailift-landing-v3.html
python3 tools/restyle_landing.py         landing/mailift-landing-v3.html          landing/mailift-landing-v4.html
python3 tools/embed_survey.py            landing/mailift-landing-v4.html          landing/mailift-landing-v5.html
```

Ogni tool verifica un'invariante di **non-perdita di contenuto**: confronta il multiset
dei nodi di testo prima e dopo (`collections.Counter`). Se sparisce anche una frase, esce
con codice 1. Serve perché i patch *inseriscono* testo dentro elementi esistenti, quindi
un confronto per sottostringa contigua darebbe falsi negativi.

Anteprima locale:

```bash
python3 tools/serve_static_gzip.py --dir landing --port 4600
```

(oppure la voce `speedlab` in `.claude/launch.json`)

---

## 3. Cosa deve fare Lorenzo, in ordine

### 3.1 — PRIMA: il CSS su GoHighLevel

`landing/ghl-survey-mailift.css` → **Survey "Survey 4" → Styles → Custom CSS**.

Survey id: `W8hTZ3pjIZ33wvU03raf`.

**L'ordine non è opzionale.** Senza il CSS attivo, GHL rende il primo step a 328px
mentre la landing ne riserva 210: si vede un salto di ~130px, oltre al widget bianco
incollato sul fondo scuro.

### 3.2 — POI: l'HTML nel funnel

`landing/mailift-landing-v5.html` va nel blocco custom-code del funnel. Non ho accesso
al funnel, quindi questo passaggio non l'ho mai potuto verificare in produzione.

### 3.3 — Da verificare dopo la pubblicazione

- Il **form** (non il questionario) mostrava un rettangolo bianco in locale: è Cloudflare
  Turnstile che rifiuta di renderizzarsi su `localhost`. Non è più in pagina — v5 usa il
  questionario, che Turnstile non ce l'ha — ma se si torna al form vale ancora.
- Il questionario in locale carica e funziona: **non** è bloccato da Turnstile.

---

## 4. Difetti del questionario che il CSS non risolve

Verificati sulla pagina live, non sulla config.

| # | Cosa | Dove si corregge |
|---|------|------------------|
| 1 | Il link "Informativa sulla Privacy" punta a **`https://www.example.com/`** | builder, elemento testo slide 3 |
| 2 | Il campo email è etichettato **"Gmail"** | builder, slide 2 |
| 3 | La domanda finale è *"Quale è il tuo attuale fatturato Mensile? 1"* — l'`1` in coda, "Qual è" scritto male | custom field `bW87MPPTFNr51QBtNZmG` |
| 4 | Bottoni **"Next" / "Submit" / "Go Back"** in inglese dentro un form italiano | footer settings del survey |
| 5 | Si scarta solo "Meno di 10.000€/mese", ma la landing dice "€400.000+ l'anno" = **€33k/mese**: chi sta a 10–25k passa | conditional logic del survey |
| 6 | Il redirect va a "Consulenza strategica **30 min**" mentre la landing parla di 60 minuti; quella pagina promette anche "un 30% extra al fatturato mensile" — lo stesso numero che sulla landing porta ancora il disclaimer "dato da validare" | booking `3IIFrrczXhMvLYQAL4md` |

Il **numero 1 è il più urgente**: è un form che raccoglie telefono e consenso esplicito,
in Italia, con un link privacy che punta a example.com.

---

## 5. Da pulire in GHL

Durante i test ho **inviato il questionario per sbaglio**: selezionare uno scaglione di
fatturato fa avanzare da solo, ed essendo l'ultimo step ha inviato.

- Contatto toccato: **`EDYK0pWdwpc7lFeUBhAb`** — "test webhook diagnostic", già esistente
  da aprile, già taggato `scartato`. Nessun contatto nuovo creato.
- Ci è finito sopra: telefono `+393331234567`, fatturato "25.000 – 50.000€/mese".
- `dateUpdated` = 2026-07-28T11:50:08Z.
- **Il pixel Meta è caricato dentro il questionario** (`fbevents.js`). Se c'è un evento
  Lead agganciato all'invio, con ogni probabilità ne è partito uno falso: da controllare
  in Events Manager ed eventualmente escludere.

Non l'ho cancellato: le regole di progetto dicono archiviare sì, cancellare no.

---

## 6. Domande aperte per Lorenzo

Bloccano il passaggio da placeholder a copy definitiva.

1. **Che numero aggregato può rivendicare onestamente** nell'hero. La proof-bar mostra
   ancora `≈30%` con il suo disclaimer *"dato medio interno da validare… prima della
   pubblicazione definitiva"*.
2. **I loghi dei clienti one-shot** (Kalishoes, Partylandia, Treemme, Symposium) sono
   usabili? Il markup della riga loghi è già in pagina, **commentato**, con l'istruzione
   di non scommentarlo senza permesso dei clienti.
3. **La sezione fiducia resta la più debole della pagina** — è una biografia del founder
   dove il competitor mette venti clienti che parlano. Serve, in ordine di forza:
   una testimonianza vera con nome/brand/numero; il badge Klaviyo Partner se lo è;
   oppure due numeri (da quanti anni, su quanti brand). Non ho inventato credenziali.
4. Da fasi precedenti, mai risolte: caricare `landing/inter-var-latin.woff2` su GHL media
   e passare l'URL (`--font-url`) per portare l'LCP da 2,04s a 1,28s; URL social reali per
   `sameAs`; conferma o rifiuto del cambio `<title>`.

---

## 7. Trappole tecniche, per chi riprende

Costate tempo, vale la pena saperle.

**Specificità su GoHighLevel.** GHL genera i suoi stili con selettori come
`#_builder-form .form-builder--item input[type=text][class=form-control]` — 1 id + 3
attributi — e ci mette già `!important`. A parità di `!important` vince la specificità
più alta: un `#_builder-form` singolo perde. Nel CSS l'id è **scritto due volte**
(`#_builder-form#_builder-form`) per arrivare a 2 id e vincere qualunque sia l'ordine di
iniezione. Non è un refuso.

**`getComputedStyle` mente, gli screenshot no.** Nel contesto di valutazione del browser
MCP, leggere lo stile calcolato subito dopo aver iniettato un `<style>` restituisce valori
vecchi — anche a distanza di più chiamate. Due volte ho creduto che una regola non
funzionasse quando funzionava. **Verifica con uno screenshot**, non con `getComputedStyle`.

**`content-visibility: auto`** sulla landing rende gli offset *stimati*: `scrollIntoView`
non arriva dove dovrebbe e le animazioni fuori schermo restano ferme. Per misurare,
iniettare `*{content-visibility:visible!important}` — solo per la misura, non nel file.

**Il marquee gira a `-50%`, non `-100%`.** La lista contiene due copie identiche: a metà
corsa la copia 2 è dove stava la copia 1 e il salto non si vede. Il sito live usa `-100%`
e lascia un buco visibile prima di ripartire.

**Parsing HTML con regex.** Le work-card erano `<figure>`, non `<div>`: un pattern che
cercava tre `</div>` di fila si è mangiato la sezione founder. In `restyle_landing.py` c'è
`fine_div()`, un contatore di annidamento. Usare quello.

**L'altezza riservata dell'iframe deve combaciare con il PRIMO step**, non con il più
alto. L'iframe è `loading="lazy"`: si carica scrollando, e lo scroll *non* è un input che
esclude uno shift dal calcolo del CLS. Gli step successivi (fino a ~545px) crescono dopo
un clic, quindi sono input-adiacenti e non pesano.

---

## 8. Numeri misurati

| | v3 → v4 | v4 → v5 |
|---|---|---|
| FCP / LCP | ±1 ms | invariato |
| CLS | **−0,069** (le 3 immagini rotte collassavano) | invariato |
| Peso | 89,6 → 96,4 KB | 96,4 KB |

Contrasto sulle sezioni chiare: 16 elementi controllati, **nessuno sotto la soglia WCAG AA**.
CSS del questionario: 62 blocchi scritti, 62 regole parsate, nessuno scartato.

---

## 9. File

```
landing/mailift-landing-v5.html    ← deliverable
landing/ghl-survey-mailift.css     ← da incollare su GHL
landing/mailift-landing-v4.html    ← versione con il form al posto del questionario
landing/inter-var-latin.woff2      ← da caricare su GHL media, mai fatto

tools/optimize_landing_speed.py
tools/optimize_landing_seo.py
tools/embed_ghl_form.py
tools/restructure_landing.py
tools/restyle_landing.py
tools/embed_survey.py
tools/serve_static_gzip.py
```

Niente di tutto questo è committato: la landing e i tool sono ancora untracked in git.
