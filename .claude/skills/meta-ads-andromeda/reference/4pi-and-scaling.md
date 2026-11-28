# GPT, analisi 4PI e scaling budget

## GPT — Gross Profit per Transaction (profitto lordo per transazione)

La metrica su cui giudicare gli annunci. **Non** il ROAS: il ROAS è un rapporto, può sembrare ottimo mentre guadagni **meno**. Aggiungi GPT come **metrica personalizzata** in dashboard.

Ti servono solo **4 numeri** per annuncio: **Spesa**, **CPA** (quanto costa chiudere una vendita), **AOV** (valore della vendita), **Profitto = GPT**.

**Esempio (perché il ROAS mente):**
- Annuncio A: ROAS 4x, CPA $10, AOV $40 → **GPT $30**.
- Annuncio B: ROAS 2x, CPA $60, AOV $120 → **GPT $60**.

B ha metà del ROAS ma **il doppio del profitto** per vendita. Il ROAS non conta. Conta il risultato aziendale.

**Trovare l'annuncio peggiore:** l'annuncio con **GPT sotto la media** della campagna. È quello candidato alla sostituzione — non quello col ROAS più basso.

## Analisi 4PI

Quattro metriche per capire **come il sistema sta usando** ogni annuncio nel funnel: **Spend, Frequency, CPM, Cost per Result**.

### Frequency — NON è indicatore di fatica

Indica **dove** Meta usa l'annuncio nel funnel. Frequenza giornaliera:
- **1.05** = ~5% ha visto l'annuncio due volte → l'annuncio serve a raggiungere **nuovi** clienti (prospecting).
- **1.95** = ~95% l'ha visto due volte → Meta lo sta usando per **retargeting**.

Tre motivi comuni per cui la frequenza sale:
1. Il pubblico **freddo non apprezza** l'annuncio: segnali di engagement/conversione deboli → Facebook smette di espandere a nuovi utenti. (Di solito: **alta freq + bassa spesa**.)
2. Continui a **riavviare il sistema** (troppi annunci nuovi, modifiche a budget/offerte/pubblico) → dati mai stabili, Meta ripiega su chi già conosce. (Di solito: **alta freq + bassa spesa**.)
3. L'annuncio **converte molto bene su pubblico caldo**: può restare profittevole anche ad alta frequenza (fa un ottimo lavoro a valle).

> La **creatività** definisce il target. La **frequenza** è come capisci chi viene targettizzato.

### CPM — costo e qualità dell'attenzione

Competi con annunci **e** con contenuti organici (amici, creator, meme). Fattori:
- **Domanda/offerta**: il pubblico più vicino all'acquisto lo vogliono anche i concorrenti → offerta minore, domanda maggiore → **CPM più alto**.
- **Qualità esperienza**: annunci con UX migliore possono avere **CPM più bassi**, anche in pubblici competitivi. UX scadente → paghi di più solo per consegnare. Il CPM è un indicatore di **qualità e competitività** dell'attenzione.

### Cost per Result — NON è indicatore di qualità

Indica **quanto quell'annuncio ha contribuito alla conversione effettiva**:
- **Basso** = probabilmente fa **meno lavoro**, compare **a fine funnel** (retargeting/chiusura).
- **Alto** = probabilmente fa **più lavoro**, crea domanda **a monte** (prospecting: attira attenzione, crea interesse, guadagna fiducia).

Gli annunci top-funnel hanno quasi sempre CPA peggiore: è **normale**. Ottimizzare tutto verso CPA basso/ROAS alto = spingere il budget solo a fondo funnel → l'imbuto si svuota, frequenza e CPM salgono, il CAC sale, i ricavi si fermano. Hai ottimizzato per **efficienza** invece che per **crescita**.

### I 3 pattern da riconoscere

1. **Ottimo annuncio TOP-funnel:** spesa **sopra** media, frequenza **sotto** media, CPM **sotto** media, cost per result **sopra** media (accettabile, purché non tale da renderlo una zavorra). Cattura attenzione, prepara il terreno.
2. **Ottimo annuncio BOTTOM-funnel:** frequenza **sopra** media, CPM **sopra** media, cost per result **migliore** della media, spesa **significativa** (dovrebbe essere l'annuncio con la spesa più alta). Ritarget/chiude; migliora man mano che il funnel si riempie.
3. **CAMPANELLO D'ALLARME:**
   - Cost per result **alto** ma continua a ricevere **grande spesa** → attira il tipo di attenzione **sbagliato** (gente che non comprerà). Zavorra sul bilancio.
   - Frequenza sopra media + CPM sopra media **ma** cost per result **non** migliore degli annunci di acquisizione → parla a pubblico caldo ma **non converte**: assorbe budget che servirebbe altrove.

## Le 2 azioni possibili dopo un'analisi 4PI

### 1. Ottimizzazione per sottrazione (la più semplice/veloce)

Rimuovi l'annuncio che **danneggia** il sistema → il budget si redistribuisce naturalmente sugli annunci buoni. Scali i vincitori **senza toccare il budget**. Se stai pubblicando **più di ~8 annunci**, **parti da qui**: individua quelli con spesa significativa **e** chiari campanelli d'allarme e spegnili.

### 2. Colmare le lacune del funnel (problema di copertura)

Se **non** c'è un chiaro campanello d'allarme, non hai un problema di "cosa spegnere" ma di **copertura**. Si manifesta così:
- Tutto ok finché **non alzi il budget**; poi CPM/frequenza/cost per result peggiorano in generale → non stai **riempiendo** il funnel → testa annunci **top-funnel** migliori.
- Un singolo annuncio di acquisizione **assorbe tutta la spesa** e il CPA peggiora → sostituisci/raffina **quell'annuncio di prospecting**.
- Niente si comporta come un annuncio **bottom-funnel** capace di spendere → non hai un **sistema di chiusura** → testa un annuncio ad alta frequenza / CPM più alto / CPR migliore (prendi un'idea di prospecting che funziona e crea una **v2** per chi ha già visto la prima).

## Scaling budget

Il budget **amplifica ciò che già esiste**: prima sai cosa stai amplificando. Come costruire una casa: non metti il tetto prima dei muri. **3 fasi in ordine** (la maggior parte salta alla fase 3 e rovina tutto):

1. **Fondamenta:** traccia il **profitto** (i 4 numeri, GPT in dashboard), non le metriche di piattaforma.
2. **Analisi:** guarda le campagne che spendono di più e trova quelle col **minor profitto per vendita** → leva immediata.
3. **Budget:** spegni prima i peggiori (spegnere = modifica di budget, **mai >20% della spesa giornaliera**).

### Checklist prima di scalare

- CPA e GPT **relativamente stabili**? Sì → avanti.
- Ci sono altri annunci-zavorra da rimuovere? Sì → ottimizza prima (massima leva).
- *"Se domani il mio CPA aumentasse del 10-20%, sarei ancora redditizio?"* No → c'è ancora lavoro. Sì → puoi adeguare il budget con sicurezza.

### 3 metodi di scaling (scegli in base a stabilità, fiducia, aggressività)

- **Lineare** — aggiungi un **importo fisso** a intervalli regolari (es. +$10-50/giorno). Stabile, lento; ogni aumento pesa una % sempre minore. Usa **regole automatiche**. Adatto quando il sistema è stabile e proteggere la stabilità conta più della velocità. (+$10/giorno = >$3.000/giorno in più tra un anno.)
- **Frazionario** — aumenti di una **%** a intervalli (es. +2%/giorno). Veloce ma volatile (il sistema ha meno tempo per assorbire). Adatto quando **superi di molto** l'obiettivo. (+2%/giorno può sestuplicare il budget in 90 giorni.)
- **Marginale** (il preferito) — l'incremento dipende dalla **performance attuale**. Regola tipo: *se il CPA a 7 giorni è sotto target, aumento il budget di una piccola %, mai più di quanto consente il margine*. Es.: target CPA $50, attuale $45 → +5% (anche senza vendite extra resti in attivo). Adatto a sistema maturo con target CPA chiaro; l'account si adatta da solo.

### Scaling DOWN (quando il CPA schizza)

1. **Ottimizza prima, non il budget:** spegni gli annunci con GPT più basso, lascia che il budget si riallochi e il sistema si autoregoli. Spesso il problema non è il budget ma **come Andromeda lo sta usando**.
2. **Valuta:** intervieni sul budget **solo** quando le prestazioni sono **chiaramente e costantemente** fuori range. Non reagire a una brutta giornata (se ogni settimana migliora, è rumore).
3. **Riduci a metà della velocità con cui salivi:** salivi +10% → scendi −5%; aggiungevi $50 → togli $25. Poi **non toccare nulla per 48-72h**: lascia che la spesa si ridistribuisca sui migliori.
