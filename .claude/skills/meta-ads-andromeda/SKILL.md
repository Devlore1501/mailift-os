---
name: meta-ads-andromeda
description: "Metodo Meta Ads post-Andromeda (stile Disruptor) per eCommerce DTC. Usa quando Lorenzo o un cliente lavora su campagne Meta/Facebook: struttura account, annuncio 322, analisi 4PI, metrica GPT, Olympic Rings, scaling budget, Customer Lifecycle Strategy (acquisizione nuovi clienti). Trigger: meta ads, facebook ads, andromeda, 322, 4pi, scalare campagne, budget ads, test creativi, nuovi clienti."
---

# Meta Ads — Metodo Andromeda (Disruptor)

Framework completo per gestire e scalare campagne Meta (Facebook/Instagram) **dopo l'aggiornamento Andromeda** (aprile 2026, che ha eliminato i flexible ads). Vale per l'ICP Mailift: eCommerce DTC italiano, Shopify + Klaviyo, che vuole ridurre dipendenza da paid e scalare in modo redditizio.

> **Regola d'oro:** non si ottimizza per una singola metrica pubblicitaria (ROAS, CPA, CTR, CVR). Si ottimizza per **una sola domanda**: *"Posso spendere più soldi domani rimanendo redditizio?"* Il segnale che conta è il **volume di profitto** (fatturato totale − spesa pubblicitaria totale), non il rapporto ROAS.

## Mentalità: agricoltore, non cacciatore

- **Cacciatore** = misura il successo sul ROAS/CPA giornaliero, insegue la prossima vittoria, vive di oscillazioni a breve. → non scala.
- **Agricoltore** = costruisce un **sistema** di annunci complementari (una squadra), lo protegge e lo scala con le risorse (profitto) che il sistema stesso genera. → scala.
- Gli annunci Facebook sono un **lavoro di squadra**. Non si cerca il singolo annuncio-vincitore da isolare e sfruttare: si costruisce la squadra migliore e si sostituisce il giocatore peggiore. Messi da solo non vince le partite.

## Perché "testare tanti annunci" fa peggiorare tutto

Ogni annuncio è di fatto una webpage che compete nel feed con un **estimated action rate**; ogni nuovo annuncio parte da **zero**. Nei primi giorni Meta mostra i nuovi annunci al pubblico **più caldo** (più propenso a cliccare). Quindi:
- I nuovi annunci sembrano ottimi per 2-3 giorni, poi crollano.
- I vecchi best performer sembrano peggiorare (gli viene tolto budget/credito).
- Andromeda **penalizza** chi lancia troppi annunci. La diversità creativa **non** si misura in volume di annunci: pochi annunci con **ruoli diversi**.

## Il ciclo decisionale (impararlo a memoria)

1. **Delivery** — l'annuncio ha generato spesa? No → non competitivo, si ricomincia.
2. **Evaluation** — con la spesa, il **volume di profitto** della campagna è aumentato? Sì → successo, a prescindere da qualsiasi singola metrica. No → fallimento, si ricomincia.
3. **Scale** — profitto su → alza il budget. Continua finché il profitto smette di migliorare, poi torna alla fase di test.

## Le 5 discipline (indice)

1. **Struttura account (Andromeda 1)** e **annuncio 322** → [reference/322-and-structure.md](reference/322-and-structure.md)
2. **Metrica GPT** (Gross Profit per Transaction) e **come trovare l'annuncio peggiore** → [reference/4pi-and-scaling.md](reference/4pi-and-scaling.md)
3. **Analisi 4PI** (Spend, Frequency, CPM, Cost per Result) e le 2 azioni → [reference/4pi-and-scaling.md](reference/4pi-and-scaling.md)
4. **Scaling budget** (lineare / frazionario / marginale) e scaling down → [reference/4pi-and-scaling.md](reference/4pi-and-scaling.md)
5. **Customer Lifecycle Strategy** (acquisizione nuovi clienti) → [reference/customer-lifecycle.md](reference/customer-lifecycle.md)

E il modello di sistema completo: **Olympic Rings** (5 concetti) → [reference/322-and-structure.md](reference/322-and-structure.md).

## Come usare questo skill

Quando devi analizzare/decidere su una campagna Meta di un cliente Mailift:

1. **Chiedi/recupera i 4 numeri** per gli annunci in questione: **Spesa, CPA, AOV, GPT** (profitto lordo per transazione). Senza GPT non si decide nulla — è una metrica personalizzata da aggiungere in dashboard.
2. Applica il **ciclo decisionale** sopra: la domanda è sempre *"il volume di profitto è cresciuto?"* e *"posso spendere di più domani?"*.
3. Per diagnosticare *come* Meta sta usando ogni annuncio, applica l'**analisi 4PI** (reference).
4. Per intervenire scegli **una** delle due azioni: *ottimizzazione per sottrazione* (spegni la zavorra) o *colmare le lacune del funnel* (testa un nuovo annuncio dove manca copertura).
5. Per scalare, verifica prima la **checklist di stabilità** e poi scegli il **metodo di scaling** adatto al livello di maturità dell'account.

## Regole rapide (guardrail)

- **Mai** giudicare un test su ROAS/CPA/CTR isolati. Solo volume di profitto.
- **Mai** spegnere qualcosa che sta già funzionando per inseguire un nuovo vincitore.
- Spegnere un annuncio **è** una modifica di budget: **mai spegnere >20% della spesa giornaliera** in un colpo.
- Scala **verso il basso a metà velocità** con cui scali verso l'alto, poi aspetta 48-72h senza toccare nulla.
- Il **worst ad** = quello con **GPT sotto la media** della campagna (non il ROAS più basso).
- Non reagire a una brutta giornata: se ogni settimana migliora, è solo rumore.
- **MAI** modificare campagne/flussi/segmenti live di un cliente senza OK esplicito di Lorenzo (regola CLAUDE.md). Questo skill serve a **decidere e proporre**, non a eseguire modifiche in autonomia sugli account cliente.

## Nota su strumenti AI creativi

Post-aggiornamento, Meta genera **nativamente** immagini/testi/video (Brand Memory: impara tono/voce del brand e cosa converte **nella tua nicchia** in base a chi guadagna). Spesso rende superflui tool AI esterni per prime bozze. Enhancement da **usare**: ritocchi visivi, brightness/contrast, descrizioni dinamiche, commenti pertinenti. Da **evitare**: CTA potenziate, overlay, modifiche a immagini/sfondi/testo/musica, link al sito. Ora si può personalizzare **ogni permutazione** (crop, posizionamento, copy, URL) e instradare creatività diverse a funnel/landing diversi. Controlla sempre le anteprime avanzate prima di pubblicare.
