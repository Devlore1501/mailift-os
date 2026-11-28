# Entry Offer — Revenue Leak Report (reverse lead magnet)

*v1.0 · 05/08/2026 · lista MyLeadFox 1.119 eCommerce IT → 888 in ICP → Top 30*

---

## 1. L'offerta

**Cosa diamo:** un'analisi gratuita che quantifica quanta revenue il brand sta perdendo
sul canale email — il *Revenue Leak Report*.

**Perché è un reverse lead magnet:** il valore non arriva *dopo* l'opt-in, arriva *dentro
il primo messaggio*. Nel cold email c'è già il calcolo fatto sui loro dati pubblici
(traffico stimato, stack email rilevato, pixel attivi). L'opt-in serve solo a passare dalla
stima all'analisi sui dati reali. Non chiediamo attenzione in cambio di un PDF: diamo il
numero, poi offriamo il dettaglio.

**Asset:**
- Calcolatore/quiz → `https://report.mailift.com/quiz` ✅ verificato online il 05/08/2026
- Booking call → `https://go.mailift.com/widget/booking/3` ⚠ **restituisce 404** (URL preso da
  `landing/optin-calcolatore.html`). Da correggere prima di usarlo in qualsiasi sequenza —
  per ora nessuno script lo linka, la CTA è sempre reply o calcolatore.

**Scala dell'offerta:** messaggio (stima gratis) → calcolatore (report personalizzato) →
call 20 min → Setup 2.000€ / Rebuild 1.500–2.000€ → Retainer 2.000€/mese.

**Non promettiamo mai:** risultati garantiti, percentuali sul loro fatturato reale (non lo
conosciamo), accesso a dati che non abbiamo.

---

## 2. Le tre regole di copy

1. **Un numero solo per messaggio.** Più numeri = meno credibilità, non più.
2. **Dichiara la fonte della stima.** "Dati pubblici, quindi approssimativi" disinnesca sia
   il "come fai a saperlo?" sia il "non è vero". La trasparenza è il ponte di credibilità.
3. **Prima riga = osservazione verificabile su di loro**, mai su di noi. Se la prima riga
   funziona anche cancellando il resto della mail, è buona.

**Lessico da usare** (dal VoC reale, `knowledge/voice-of-customer-ads-bank.md`):
secchio bucato · traffico già pagato · margini che si mangiano le ads · lista ferma ·
soldi lasciati sul tavolo · "se spengo le ads smetto di vendere".

**Lessico da evitare:** "email marketing strategico", "soluzioni personalizzate",
"partner di crescita", "vorrei presentarti la nostra agenzia", qualunque frase che possa
comparire identica in 500 altre email.

---

## 3. Segmentazione (determina lo script)

| Segmento | Chi | Lead in lista | Angle |
|---|---|---|---|
| **A** | Klaviyo già installato | 81 | Paghi già lo strumento giusto e sta rendendo un quinto |
| **B** | ESP generalista (Mailchimp, Brevo, Sendinblue…) | 278 | Strumento non eCommerce-native: i flussi che fanno i soldi non esistono |
| **C** | Nessun ESP rilevato | 529 | Traffico pagato che esce senza lasciare l'email |

Il segmento è già calcolato in `.tmp/leads_scored.csv` (colonna `segmento`).

---

## 4. Sequenza — Segmento A · Klaviyo attivo

> Il più caldo: hanno già budget, già lo strumento, già la convinzione che l'email serva.
> L'unica obiezione vera è **"le email le facciamo già"**. Va disinnescata nell'email 1.

### A1 — Giorno 0

**Oggetto (A):** Klaviyo su {{brand}}
**Oggetto (B):** una domanda sui vostri flussi

```
Ciao {{nome}},

ho visto che su {{sito}} avete Klaviyo attivo — quindi questa mail te la
risparmio in parte: sai già che l'email conta.

La domanda è un'altra: quanto fa oggi sul totale?

Sui brand con cui lavoriamo, quando arriviamo, l'email fa il 5-10% del
fatturato. Il benchmark del canale è 25-40%. La differenza non è un
problema di copy: è che i flussi post-acquisto e di riattivazione o non
ci sono o non sono mai stati toccati dopo il setup iniziale.

Se su {{sito}} il numero è sotto il 20%, ti dico esattamente da dove
arriva il gap e in che ordine chiuderlo. Gratis, senza call: ti mando
l'analisi scritta.

Ti va se te la preparo?

Lorenzo
Mailift — Email Profit System per eCommerce
```

### A2 — Giorno 3

**Oggetto:** Re: Klaviyo su {{brand}}

```
Ciao {{nome}},

ti lascio il calcolo che facevo io, così hai il numero anche se non
rispondi.

Stime pubbliche su {{sito}}: ~{{visite}} visite/mese. Se converti in
linea col mercato, sono circa {{fatturato}} al mese di volume.
A benchmark, l'email dovrebbe portarne sui {{revenue_email_attesa}}.

Se oggi sei sotto, la differenza è la cifra che stai lasciando sul
tavolo ogni mese — con traffico che hai già pagato.

Il calcolatore che usiamo internamente è qui, ci metti 2 minuti e ti
esce il tuo numero reale (non serve collegare niente):
https://report.mailift.com/quiz

Lorenzo
```

### A3 — Giorno 7 — *belief shift*

**Oggetto:** il flusso che quasi nessuno accende

```
Ciao {{nome}},

l'errore che vedo più spesso su Klaviyo già installato non è il
carrello abbandonato — quello lo accendono tutti.

È il post-acquisto. Il cliente compra, riceve la conferma d'ordine di
Shopify, e poi silenzio fino alla prossima promo. In quella finestra
lì — 7-30 giorni dall'ordine — c'è il secondo acquisto, che costa zero
in pubblicità.

Su un brand con cui lavoriamo, sistemare solo quella finestra ha
spostato il fatturato del +134% in 6 mesi. Non è magia: è che il
secondo acquisto smette di dipendere dalle ads.

Se vuoi sapere quanto vale quella finestra su {{brand}}, il numero te
lo do io: rispondi "sì" e te lo calcolo.

Lorenzo
```

### A4 — Giorno 12 — chiusura loop

**Oggetto:** chiudo qui

```
{{nome}}, chiudo il thread — non voglio insistere.

Se in futuro ti serve un secondo paio d'occhi sui flussi Klaviyo,
sai dove trovarmi. Il calcolatore resta lì:
https://report.mailift.com/quiz

In bocca al lupo con {{brand}},
Lorenzo
```

---

## 5. Sequenza — Segmento B · ESP generalista

> Angle: lo strumento sbagliato è una *notizia*, non un giudizio. Non farli sentire stupidi.

### B1 — Giorno 0

**Oggetto (A):** {{esp}} su {{brand}}
**Oggetto (B):** i 4 flussi che {{esp}} non fa

```
Ciao {{nome}},

ho notato che {{brand}} gira su {{esp}}. Funziona benissimo per le
newsletter — il problema è che non è nato per l'eCommerce.

Tradotto: i quattro flussi che generano ~70% della revenue email
(carrello abbandonato con dati prodotto, browse abandonment,
post-acquisto, winback su chi non ricompra) o non ci sono o partono
senza il catalogo agganciato.

Non è un problema di quanto scrivi. È che il canale che dovrebbe fare
il 25-40% del fatturato ne fa il 3-5%, e la differenza la stai
compensando in ads.

Ti preparo l'analisi di quanto vale il gap su {{sito}}? Gratis,
niente call: te la mando scritta.

Lorenzo
Mailift — Email Profit System per eCommerce
```

### B2 — Giorno 3

**Oggetto:** Re: {{esp}} su {{brand}}

```
Ciao {{nome}},

il numero, così ce l'hai comunque.

{{sito}} fa circa {{visite}} visite/mese (stima pubblica, quindi
approssimativa). Di quelle, il 97-98% esce senza comprare — normale,
succede a tutti. Il punto è quanti di quelli escono senza nemmeno
lasciarti l'email: con un popup a benchmark ne recuperi ~{{iscritti_benchmark}}
al mese, che è la materia prima dei flussi.

Senza flussi eCommerce-native, però, quei contatti restano una lista
a cui mandi newsletter. Non un asset che vende.

2 minuti per il tuo numero reale: https://report.mailift.com/quiz

Lorenzo
```

### B3 — Giorno 7 — *belief shift*

**Oggetto:** "abbiamo già Mailchimp"

```
Ciao {{nome}},

la risposta che ricevo più spesso a questa mail è: "abbiamo già uno
strumento per le email".

Vero — ma è come dire che hai già un mezzo perché hai la bici, quando
il problema è portare 20 quintali. Non è la stessa categoria di
strumento.

La differenza pratica: un ESP eCommerce-native vede il catalogo, sa
cosa ha guardato ogni singolo contatto, e manda *quel* prodotto a
*quella* persona nel momento giusto. Un ESP generalista manda a tutti
la stessa cosa e spera.

Su {{brand}} la differenza vale circa {{revenue_email_attesa}} al mese
di potenziale. Vuoi che te la quantifichi sui tuoi dati?

Lorenzo
```

### B4 — Giorno 12

**Oggetto:** chiudo qui

```
{{nome}}, ultimo messaggio, poi ti lascio in pace.

Se un giorno vuoi capire quanto vale davvero la lista di {{brand}},
il calcolatore è qui: https://report.mailift.com/quiz

Buon lavoro,
Lorenzo
```

---

## 6. Sequenza — Segmento C · Nessun ESP rilevato

> Awareness più bassa: non sanno di avere il problema. Serve *mostrare* la falla, non
> proporre la soluzione. Nessuna menzione di Klaviyo o di "email marketing" nell'email 1.

### C1 — Giorno 0

**Oggetto (A):** {{visite}} visite su {{sito}}
**Oggetto (B):** una cosa che ho notato su {{brand}}

```
Ciao {{nome}},

su {{sito}} vedo {{pixel}} attivi: state comprando traffico.

Stime pubbliche: ~{{visite}} visite al mese. Di queste, il 97-98%
esce senza comprare — è fisiologico, capita a chiunque.

La domanda vera è: di quel 97% che se ne va, quanti ti lasciano
almeno l'email prima di uscire?

Se la risposta è "pochi", stai pagando due volte lo stesso visitatore:
una volta oggi in ads, e una domani quando torna — se torna.

Ti mando l'analisi di quanto vale quella perdita su {{brand}}?
Gratis, nessuna call.

Lorenzo
Mailift — recuperiamo revenue dal traffico che hai già pagato
```

### C2 — Giorno 3

**Oggetto:** Re: {{visite}} visite su {{sito}}

```
Ciao {{nome}},

il conto in due righe, poi ti lascio decidere.

{{visite}} visite/mese. Un popup che converte a benchmark ti porta
~{{iscritti_benchmark}} contatti nuovi al mese. Su base annua è una
lista che vale, da sola, una quota di fatturato a costo pubblicitario
zero.

Oggi su {{sito}} non vedo niente che stia raccogliendo quei contatti
in modo sistematico. Il traffico entra, guarda, esce, e non torna se
non lo ripaghi.

Il calcolatore ti dà il tuo numero in 2 minuti:
https://report.mailift.com/quiz

Lorenzo
```

### C3 — Giorno 7 — *belief shift*

**Oggetto:** "le email non le apre più nessuno"

```
Ciao {{nome}},

me lo sento dire spesso — a una cliente l'aveva detto la sua agenzia
precedente, testuale: "le email non le apre più nessuno".

I dati dicono un'altra cosa. Sui brand eCommerce, l'email dovrebbe
fare il 25-40% del fatturato. Non perché la gente ami le newsletter,
ma perché è l'unico canale dove il contatto è tuo e il contatto costa
zero ogni volta che lo usi.

Quello che non funziona più è la newsletter uguale per tutti. I flussi
automatici, quelli, funzionano meglio di prima — perché arrivano nel
momento in cui la persona sta già pensando al prodotto.

Se vuoi il numero specifico di {{brand}}, te lo calcolo io: rispondi
"sì" e basta.

Lorenzo
```

### C4 — Giorno 12

**Oggetto:** chiudo qui

```
{{nome}}, ultimo messaggio.

Se ti interessa capire quanto lascia sul tavolo {{brand}} ogni mese,
il calcolatore è qui: https://report.mailift.com/quiz

Altrimenti buon lavoro davvero,
Lorenzo
```

---

## 7. DM Instagram (tutti i segmenti)

Su questa lista quasi tutti i lead hanno un profilo IG. Il DM funziona **solo se corto**:
niente numeri, niente link nel primo messaggio (l'algoritmo penalizza e sembra spam).

**Messaggio 1**
```
Ciao {{nome}}! Ho guardato {{sito}} — complimenti, {{osservazione_specifica}}.
Una domanda veloce: le email vi portano più o meno del 20% del fatturato?
```

**Messaggio 2 (dopo risposta)**
```
Immaginavo. È la media di quasi tutti, e di solito è un problema di flussi,
non di contenuti. Ti preparo l'analisi di quanto vale il gap da voi? Gratis,
te la mando scritta qui — se poi non ti dice niente, amen.
```

---

## 8. Script telefonico (794 lead hanno il numero)

Apertura in 15 secondi, permesso esplicito, niente pitch.

```
"Buongiorno, sono Lorenzo di Mailift. Le rubo trenta secondi e poi decide
lei se buttarmi giù — va bene?

[pausa, aspetta il sì]

Lavoro solo su una cosa: la revenue che gli eCommerce perdono sul canale
email. Ho dato un'occhiata a {{sito}} e ho visto che {{osservazione_specifica}}.

La domanda che le faccio è una sola: oggi le email quanto le portano, più
o meno, sul totale del fatturato?"
```

**Se risponde con una percentuale sotto il 20%** → "Ecco, il benchmark è 25-40%. Le mando
l'analisi scritta di dove sta il gap, gratis, e se le sembra sensata ne parliamo. Qual è
la mail migliore?"

**Se dice "non lo so"** → "È la risposta più comune ed è già l'informazione: se non è
misurato, non è gestito. Le mando il calcolatore, ci mette due minuti."

**Se dice "ce ne occupiamo già" / "abbiamo un'agenzia"** → "Perfetto, allora il numero
ce l'avete. Me lo dice? Se è sopra il 25% le faccio i complimenti e la saluto."

**Se dice "non mi interessa"** → "Ci sta. Le lascio solo il calcolatore via mail, poi non
la disturbo più. Buona giornata."

---

## 9. WhatsApp (solo per numeri mobili, dopo un contatto già avvenuto)

```
Ciao {{nome}}, Lorenzo di Mailift — ti scrivo qui perché via mail si perde tutto.
Ti avevo preparato l'analisi su {{brand}}: {{visite}} visite/mese e il canale email
che oggi vale una frazione di quello che potrebbe. Te la mando?
```

---

## 10. Obiezioni ricorrenti (dal VoC reale)

| Obiezione | Risposta |
|---|---|
| "Le email le facciamo già" | "Ottimo, allora il dato ce l'avete. Quanto fa sul totale? Se è sopra il 25% vi faccio i complimenti sul serio." |
| "Il ROAS con Google/Meta è 20x, l'email non regge il confronto" | "Non è un confronto: l'email lavora sul traffico che quelle ads hanno già pagato. Non sostituisce il canale, ne raccoglie gli scarti." |
| "Quanto costa?" (in email 1) | Non dare il prezzo prima dell'analisi. "Dipende da cosa esce dall'analisi — che è gratis. Da lì il range te lo dico in due minuti." |
| "Devo parlarne col socio" | "Giusto. Ti mando l'analisi in un formato che puoi girargli direttamente." |
| "Ho già avuto brutte esperienze con le agenzie" | "Lo sento spesso. Per questo comincio dando un numero, non una proposta — se il numero non ti convince, non c'è niente da discutere." |

---

## 11. Regole operative

- **Volume**: max 30 email/giorno per dominio, e mai dal dominio principale `mailift.com`
  (usare un dominio secondario con SPF/DKIM/DMARC propri e warm-up di 2 settimane).
- **Personalizzazione minima obbligatoria**: `{{nome}}` reale (non "ciao!"), `{{sito}}`,
  e almeno un dato tra `{{visite}}` / `{{esp}}` / `{{pixel}}`. Senza questi, non spedire.
- **Mai inviare senza approvazione di Lorenzo** su ogni batch (regola CLAUDE.md).
- **Tracciamento**: ogni lead contattato va in GHL con tag `outreach-lista-ago26` e stage
  iniziale, per non ricontattarlo da un altro canale in parallelo.
- **Stop immediato** alla prima risposta negativa esplicita: rimuovere da tutte le sequenze.

---

## 12. Da verificare prima del primo invio

- [ ] `{{nome}}` — il CSV MyLeadFox dà solo email generiche (`info@`): serve arricchimento
      nome titolare, altrimenti il messaggio parte già zoppo. 799/1119 hanno un'email, ma
      quasi tutte sono caselle di ruolo.
- [ ] Le stime di traffico/fatturato MyLeadFox non sono verificate: prima di citarle in
      un messaggio, spot-check su 3-5 lead.
- [ ] Dominio di invio secondario configurato e scaldato.
- [ ] Landing `report.mailift.com/quiz` funzionante e tracciata (evento GHL/CAPI).
