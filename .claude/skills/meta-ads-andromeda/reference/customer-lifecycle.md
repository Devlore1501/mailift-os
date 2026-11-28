# Customer Lifecycle Strategy — acquisizione nuovi clienti

Aggiornamento Meta (a livello di **ad set**, campagna di vendita). Serve a dire a Meta di cercare **nuovi** clienti invece di raccogliere domanda da chi è già nel tuo ecosistema. È una **decisione di strategia di consegna**, non una modifica creativa che sistemi dopo.

Utile soprattutto per: beni di consumo/abbonamenti, brand DTC con una vera curva LTV, lead gen (dove lead economici ≠ buoni clienti). Distingue *"stiamo facendo crescere il business"* da *"stiamo solo raccogliendo domanda esistente"*.

## Come si attiva

1. Crea una **nuova campagna di vendita** → a livello di ad set trovi **"Customer Lifecycle Strategy"**.
2. Menu a tendina → **"Acquisisci nuovi clienti"**.
3. **Configura le esclusioni** (NON opzionale se ti interessa il risultato finale).

## Le esclusioni: entrambi i lati

Devi impostare **tutti e due**:

- **Esclusioni da elenco clienti** (la verità del tuo **backend**): in "Escludi pubblico" → "Clienti esistenti" → aggiungi un elenco clienti / pubblico personalizzato.
- **Esclusioni da evento di acquisto sul sito** (la verità del **pixel**): Meta consente un periodo di conservazione fino a **730 giorni** → puoi escludere chi ha acquistato negli ultimi 2 anni.

**Scegli la finestra temporale in base al ciclo di riacquisto reale**, non "più lunga = più sicura":
- Consumabili (skincare, caffè, integratori): chi ha comprato 60-90 giorni fa è **ancora** cliente esistente.
- Ciclo lungo (materasso, orologio di lusso, servizio costoso): chi ha comprato 12-18 mesi fa **potrebbe non esserlo più**.

## Struttura le liste clienti (dove quasi tutti sbagliano)

Non avere **una** lista gigante chiamata "clienti" — non dice nulla né al sistema né a te. Usa **etichette**:
- clienti vs prospect
- alto valore vs basso valore
- acquirenti occasionali vs abbonati vs acquirenti ripetuti
- rimborsati / chargeback / squalificati vs affidabili

**Aggiorna le liste in modo frequente e dinamico.** Una lista vecchia non è una fonte di verità, è un reperto storico. Punta al match quality più alto possibile (se non è almeno ~8.5, c'è lavoro da fare); usa identificatori forti (non solo email/telefono/ID pubblicitario mobile).

## Misurazione (fai o muori)

Quando attivi "Acquisisci nuovi clienti", **cambiano** dimensione/performance del pubblico, CPM, CPA e i tipi di persone raggiunte. È **normale**: rendi più difficile la "strada facile" verso chi già ti conosce. Numeri diversi **non** significano automaticamente performance peggiore.

Perciò ti serve **una fonte di verità unica** = una **colonna in dashboard** che dice *"questo acquisto è di un nuovo cliente?"*.
- Se **oggi non sai misurare** l'acquisizione di nuovi clienti → **non attivarlo**. Prima la misurazione.
- Usa segnali browser + server che si supportano a vicenda; serve uno strumento terzo (anche Zapier), o partner di misurazione (Amerst, Popsicle, Elevar, Blotout — quello che preferisci).
- **Non** misurare il **CPA blended** mentre ottimizzi per nuovi clienti: i dati saranno sempre sbagliati.

## Best practice

1. **Massima precisione di prospecting via esclusioni:** combina esclusioni ovunque possibile (sito, app, elenco clienti, livello campagna). Usa **esclusioni a livelli**, non un unico blob "clienti".
2. **Qualità e freschezza del segnale:** match quality alto, identificatori forti, liste aggiornate dinamicamente.
3. **Struttura le liste per il successo** (vedi sopra): abilita anche l'ottimizzazione su obiettivi di business diversi.
4. **Misurazione:** una colonna "azione nuovo cliente" nell'account.
5. **Ottimizza sull'azione più preziosa:** non il semplice "Acquisto" (evento standard = per principianti). Usa **eventi di conversione personalizzati**: nuovo acquisto **sopra una soglia**, di un **prodotto specifico**, o che supera la **soglia di margine di contribuzione**. Obiettivo: passare da "vendere prodotti" a "**comprare flussi di cassa**".

### La sfumatura chiave sulle esclusioni

Non usarle come strumento rozzo. Chi ha speso un centesimo prima può spenderne 100 dopo. **Non** creare esclusioni che bloccano **per sempre** i clienti di basso valore. Escludi i clienti di **alto valore** → così acquisisci **nuove** persone di **alto valore**. Usa ottimizzazione + misurazione per promuovere i comportamenti giusti, non per tagliare fuori chi potrebbe diventare prezioso.

### Recupero (recall) con la finestra 730 giorni

Usa le finestre sugli eventi di acquisto per decidere **quando** un cliente smette di essere "attivo" e diventa idoneo al **recupero** (come con le email). Così non tratti un acquirente-a-30-giorni e uno-a-18-mesi come la stessa persona: proteggi l'acquisizione dall'essere diluita **e** riconquisti i clienti giusti al momento giusto.

## Aspettative e guida per fascia di spesa

Meta ottimizzerà l'**attenzione incrementale** → effetto alone su ricerca, email, social (stai spingendo verso persone non ancora sul percorso d'acquisto). **Non giudicare dal giorno 1**: a fine prima settimana non è ancora addestrato; dagli ~1 mese. Gli annunci che funzionano qui saranno un po' **diversi** da quelli che pubblichi altrove.

- **≤ $100/giorno:** imposta tutto ma **non** ottimizzare ancora per nuovi clienti. Usa l'evento "nuovo cliente" come **colonna** in dashboard per decisioni creative/budget migliori. Volume insufficiente; costi di formazione alti.
- **$100-500/giorno:** puoi **testare** l'ottimizzazione nuovi clienti, ma è ancora un lusso; interpretare i risultati richiede tracking incrementale impeccabile. Spesso meglio aspettare che la feature maturi (gli early adopter pagano di più).
- **$1.000-2.500/giorno:** test valido **se** hai misurazione incrementale solida cross-canale e una definizione chiara/misurabile di "nuovo cliente più prezioso". Qui diventa una leva strategica, non solo un problema di reporting.
- **Spesa maggiore:** ottima idea da provare, ma **senza fretta**.

> Non è un pulsante magico: non sostituisce dati di qualità, buona creatività, né la conoscenza dei tuoi margini/LTV. Più il "meta-controllo" prende il sopravvento sulle meccaniche, più contano i tuoi **input**: dati, esclusioni, definizioni di cliente, misurazioni, economics. La macchina mostra l'annuncio giusto alla persona giusta — ma **non** salva un'azienda in difficoltà.
