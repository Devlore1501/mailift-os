# Copy Email Q4 2026 — Partylandia / Prime Balloons

12 invii · ogni martedì 09:30 · 8 settembre → 24 novembre 2026

## Configurazione comune a tutti gli invii

| Campo | Valore |
|---|---|
| From email | `team@primeballoons.com` *(già in uso, dominio autenticato — non cambiare)* |
| From label | `Partylandia · Prime Balloons` |
| **Reply-To** | `info@partylandia.com` ← **oggi è vuoto, va impostato** |
| Esclusione fissa | Segmento `bounce da escludere` (UnVng6) su **ogni** invio |
| Smart sending | Attivo |
| Firma | `Barbara` / `Prime Balloons` |

**Nota sul saluto:** il template attuale usa `{{ first_name }}`. Su una lista B2B molti profili non hanno il nome
e l'email si apre con "Ciao ,". Sostituire ovunque con:
`Ciao {{ first_name|default:"" }}` — oppure usare direttamente "Ciao," senza variabile.

**Segnaposto:** tutto ciò che è racchiuso in `[[ ... ]]` va confermato da Barbara prima dell'invio.
Sono dati di produzione, minimi e date limite che non possiamo dedurre.

---

# EMAIL 1 — martedì 8 settembre

**Segmento:** Attivi 90 giorni (da creare) · escludi UnVng6
**Oggetto:** `Ripartiamo — e ci presentiamo meglio`
**Preview:** `Da oggi queste email te le scrivo io, ogni martedì. Ecco cosa aspettarti.`

Ciao {{ first_name|default:"" }},

sono Barbara, e ho fatto Partylandia insieme a mio marito.

Negli ultimi mesi ti abbiamo scritto poco. Un po' l'estate, un po' il fatto che stavamo
riorganizzando parecchie cose qui dentro. Ora ricominciamo, e voglio farlo in modo diverso.

Da oggi ricevi una sola email a settimana, il martedì mattina. Non promozioni a raffica:
una cosa utile alla volta, di solito legata ai tempi. Perché in questo lavoro il problema
quasi mai è il prezzo — è arrivare alla data giusta con il materiale pronto.

Nelle prossime settimane ti scriverò di:

— entro quando ordinare per ogni ricorrenza da qui a marzo
— cosa si può personalizzare davvero, e con quale anticipo
— come lavoriamo con le agenzie e con chi rivende

Un'ultima cosa, la più importante. Se rispondi a questa email, dall'altra parte c'è una
persona vera che legge. Se hai una data in programma, un dubbio su una quantità, o anche
solo una domanda veloce: scrivimi. Rispondo io.

A martedì prossimo,

Barbara
Prime Balloons

---

# EMAIL 2 — martedì 15 settembre

**Segmento:** Attivi 90 giorni · escludi UnVng6
**Oggetto:** `Le date entro cui ordinare, da qui a marzo`
**Preview:** `Tienilo da parte. Ogni anno qualcuno ci chiama tre giorni prima e non possiamo farci niente.`

Ciao {{ first_name|default:"" }},

la telefonata che ricevo più spesso è questa: "mi servirebbero per venerdì".

Quasi sempre è tardi. Non perché non vogliamo — perché il personalizzato ha una produzione,
e quella produzione non si comprime.

Allora ti do le date. Segnatele, o tieni questa email da qualche parte.

**Halloween — 31 ottobre**
Ordine entro il [[DATA]] per il personalizzato. Dopo, solo materiale a magazzino.

**Eventi aziendali di dicembre**
Ordine entro il [[DATA]]. È il periodo con più richieste concentrate: chi arriva dopo trova
meno scelta su colori e formati.

**Capodanno**
Ordine entro il [[DATA]].

**Carnevale 2027 — [[DATA CARNEVALE]]**
Ordine entro il [[DATA]].

**San Valentino — 14 febbraio**
Ordine entro il [[DATA]].

**Inaugurazioni di primavera**
Qui non c'è una data fissa, ma la regola è semplice: [[N]] giorni prima dell'apertura
se vuoi qualcosa di personalizzato.

Il materiale a catalogo, non personalizzato, ha tempi molto più corti: [[N]] giorni.
Se sei in ritardo, spesso è la strada giusta.

Se hai una data che non è in questo elenco, rispondi e scrivimela. Ti dico entro quando
dobbiamo partire.

Barbara
Prime Balloons

---

# EMAIL 3 — martedì 22 settembre

**Segmento:** PALLONCINI (V3YgsM) + clienti palloncini (XbjXU3) · escludi UnVng6
**Oggetto:** `Apertura negozio: quello che si vede da fuori`
**Preview:** `Il primo giorno decide come andrà il primo mese. E si gioca sul marciapiede.`

Ciao {{ first_name|default:"" }},

a giugno ti avevo scritto una cosa su chi apre un nuovo punto vendita. È stata l'email a cui
mi avete risposto di più, quindi ci torno — ma stavolta più sul pratico.

Chi apre investe nell'arredo, nel personale, nel prodotto. Giusto. Poi arriva il giorno
dell'inaugurazione e tutto quel lavoro resta invisibile a chi passa in strada.

Quello che funziona davvero è poco e visibile da lontano:

**Arco gonfiabile all'ingresso.** Si vede da fondo strada, e nelle foto è il fondale.
**Palloncini brandizzati sul perimetro esterno.** Colore e logo, ripetuti.
**Un elemento alto.** Perché in una via commerciale la battaglia è verticale, non frontale.

Le tre cose insieme, per un negozio medio, stanno in un budget che sorprende quasi sempre in
positivo. E sull'ordine oltre [[SOGLIA €]] mettiamo noi [[100 palloncini personalizzati]] in più.

L'unica cosa che serve davvero è l'anticipo: [[N]] giorni per il personalizzato. Sotto quella
soglia si può fare, ma si rinuncia a scegliere.

Hai un'apertura in programma, tua o di un cliente? Rispondi con la data, ti dico subito
cosa è ancora possibile.

Barbara
Prime Balloons

---

# EMAIL 4 — martedì 29 settembre · TEST

**Segmento:** Attivi 90 giorni · escludi UnVng6
**Oggetto:** `Halloween: da oggi hai [[N]] giorni`
**Preview:** `Non è la festa più grande dell'anno. Ma per chi ha un locale è la più facile da giocare.`

Ciao {{ first_name|default:"" }},

Halloween è il 31 ottobre. Se vuoi qualcosa di personalizzato, l'ordine va chiuso entro il
[[DATA]]. Da qui, sono [[N]] giorni.

Te lo scrivo perché è una di quelle ricorrenze che in Italia è cresciuta parecchio dal lato
commerciale, e che spesso viene lasciata perdere. Non è Natale, d'accordo. Ma proprio per
questo chi ci mette qualcosa si vede molto più degli altri.

Dove funziona meglio, dalla nostra esperienza:

**Locali e ristoranti.** Un allestimento riconoscibile all'ingresso vale una settimana di
passaparola sui social, senza spendere in pubblicità.
**Centri commerciali e negozi.** Vetrina a tema, con il tuo logo dentro l'allestimento e non
solo un adesivo sopra.
**Palestre, scuole di ballo, ludoteche.** Le serate a tema di fine ottobre sono un classico,
e il materiale personalizzato le fa sembrare organizzate da professionisti.

[[SE ESISTE MATERIALE A TEMA: elencare 2-3 configurazioni pronte con prezzo indicativo]]
[[SE NON ESISTE: "Non abbiamo una collezione a tema. Quello che facciamo è personalizzare
sui tuoi colori e sul tuo logo, che dura molto più di una decorazione stagionale."]]

Nessuno sconto e nessuna promozione: la cosa che ti serve qui è arrivare in tempo.

Se ci stai pensando, rispondi e ti dico cosa riusciamo a consegnare entro il 29 ottobre.

Barbara
Prime Balloons

> **Nota interna:** questa email è un test dichiarato. Barbara ritiene Halloween irrilevante,
> ma ha anche detto di non averlo mai spinto. Misurare apertura, click e richieste contro la
> media del blocco. Se non produce, non si ripete nel 2027 — e lo sapremo con un solo invio.

---

# EMAIL 5 — martedì 6 ottobre

**Segmento:** GONFIABILI (da creare) · escludi UnVng6
**Oggetto:** `Un gonfiabile su misura: quanto ci vuole davvero`
**Preview:** `Te lo spiego per fasi, con i giorni di ciascuna. Così sai dove si perde tempo.`

Ciao {{ first_name|default:"" }},

la domanda che mi fanno tutti prima di ordinare un gonfiabile personalizzato non è
"quanto costa". È "ce la facciamo?".

Quindi te lo spiego per fasi, con i giorni reali.

**1. Progetto — [[N]] giorni.** Ci mandi logo, colori e una misura di massima. Ti torniamo
un rendering. Questa parte per te è gratuita, anche se poi non ordini.
**2. Approvazione — dipende da te.** È qui che si perde più tempo in assoluto: il file
sbagliato, il collega che deve confermare, il cliente finale che ci ripensa.
**3. Produzione — [[N]] giorni.** Da quando approvi. Questa non si accorcia.
**4. Spedizione — [[N]] giorni.**

In totale: [[N]] giorni dalla prima email alla consegna, se non ci sono ripensamenti.

Cosa ti serve avere pronto per far partire tutto subito:

— il logo in vettoriale ([[formati]]) — se hai solo un JPG lo rifacciamo noi, ma servono giorni in più
— i colori, meglio se in codice Pantone
— dove va installato: al chiuso o all'aperto cambia il materiale
— la data dell'evento

Se hai un evento in programma anche solo come idea, mandami la data e il logo.
Il progetto lo facciamo comunque, e almeno sai cosa avresti.

Barbara
Prime Balloons

---

# EMAIL 6 — martedì 13 ottobre

**Segmento:** AGENZIE (da creare) · escludi UnVng6
**Oggetto:** `Gli eventi di dicembre si chiudono adesso`
**Preview:** `A dicembre non si produce più niente. Chi lavora a dicembre ha ordinato a ottobre.`

Ciao {{ first_name|default:"" }},

ti scrivo perché lavori con eventi, e questa è la settimana in cui vale la pena guardare
dicembre.

Ogni anno succede la stessa cosa: a fine novembre arrivano richieste per cene aziendali,
open day e allestimenti natalizi con quindici giorni di preavviso. E ogni anno dobbiamo
dire di no a qualcuno, non per capacità ma per tempi di produzione.

Chi lavora bene a dicembre ha chiuso gli ordini a ottobre.

Come lavoriamo con le agenzie:

**Preventivo.** Ci mandi il brief del cliente finale, ti torniamo un preventivo che puoi
girare così com'è, con i tuoi margini già dentro.
**Campionatura.** Su richiesta, prima della produzione.
**Consegna.** In sede o direttamente in cantiere, alla data che ci dai tu.

La data limite per consegne entro il [[DATA]] è il [[DATA]].

Se hai commesse di dicembre ancora aperte, anche solo probabili, rispondi con le date.
Blocchiamo la capacità produttiva adesso e decidiamo i dettagli dopo.

[[Se il catalogo agenzie è pronto: "Qui trovi il catalogo riservato alle agenzie →"]]

Barbara
Prime Balloons

---

# EMAIL 7 — martedì 20 ottobre

**Segmento:** Attivi 90 giorni · escludi UnVng6
**Oggetto:** `[[Nome evento]]: undici giorni per farcela`
**Preview:** `Cosa abbiamo tolto, cosa abbiamo tenuto, e perché ha funzionato lo stesso.`

Ciao {{ first_name|default:"" }},

di solito in queste email ti spiego come dovrebbero andare le cose. Oggi ti racconto una
volta in cui erano già messe male.

[[BARBARA: serve una commessa reale. Struttura da riempire:]]

**Chi.** [[Tipo di cliente, senza nome se preferisci: "un'agenzia del nord-est", "una catena
di negozi"]]
**Cosa serviva.** [[L'evento, la data, il materiale richiesto]]
**Il problema.** [[Quanti giorni mancavano, cosa mancava, cosa non si poteva fare]]
**Cosa abbiamo deciso.** [[Le due o tre scelte concrete: cambio di materiale, riduzione
quantità, produzione parziale, spedizione urgente]]
**Come è andata.** [[Il risultato, con un numero se c'è]]

Quello che mi porto dietro da quel lavoro è una cosa sola: quasi tutto è recuperabile, ma
solo rinunciando a qualcosa. Se ci fossimo sentiti dieci giorni prima, non avrebbero
rinunciato a niente.

Hai una commessa complicata sul tavolo in questo momento? Rispondi e raccontamela.
Anche solo per sapere se è fattibile.

Barbara
Prime Balloons

> **Nota interna:** unica email che dipende da materiale del cliente.
> Richiedere il caso a Barbara entro il 6 ottobre. In assenza, ripiegare su un caso anonimizzato.

---

# EMAIL 8 — martedì 27 ottobre

**Segmento:** AGENZIE · escludi UnVng6
**Oggetto:** `Partner Program: come funziona da 10 ordini in su`
**Preview:** `Non è uno sconto. È un modo diverso di lavorare insieme, che conviene a entrambi.`

Ciao {{ first_name|default:"" }},

se ordini da noi con una certa regolarità, questa email ti riguarda.

Abbiamo strutturato un programma per agenzie e rivenditori. Ti dico subito cosa non è:
non è un codice sconto e non è una promozione a tempo. È un accordo, che si attiva da
[[10]] ordini l'anno.

Cosa cambia quando sei partner:

**Condizioni dedicate.** [[Dettaglio: listino riservato / sconto per fasce di volume]]
**Priorità in produzione.** Quando il calendario è pieno — e a novembre lo è — i partner
entrano prima.
**Catalogo riservato.** Con i prezzi che puoi girare al cliente finale, già impaginato.
**Un riferimento diretto.** Non il modulo del sito: scrivi a me o a [[nome]] e hai risposta
in giornata.

Cosa chiediamo in cambio: una previsione di massima dei volumi annui. Non un impegno
vincolante — ci serve per organizzare la produzione.

[[LINK: candidati al Partner Program →]]

Se non sei sicuro di rientrare, rispondi e vediamo insieme i tuoi numeri dell'ultimo anno.

Barbara
Prime Balloons

---

# EMAIL 9 — martedì 3 novembre

**Segmento:** Attivi 90 giorni · escludi UnVng6
**Oggetto:** `Minimi, colori, file: le risposte che diamo ogni giorno`
**Preview:** `Cinque domande che riceviamo sempre. Ti do le risposte una volta per tutte.`

Ciao {{ first_name|default:"" }},

email di servizio, senza niente da vendere. Sono le cinque cose che ci chiedete più spesso
al telefono.

**1. Qual è la quantità minima?**
[[Minimo palloncini personalizzati]] per i palloncini. Per i gonfiabili non c'è minimo:
si produce il pezzo singolo.

**2. Quanti colori posso usare?**
[[Dettaglio: n. colori inclusi, cosa cambia con più colori su costo e tempi]]

**3. Che file vi serve?**
Vettoriale: [[formati]]. Se hai solo un JPG o un PNG lo ricostruiamo noi, ma servono
[[N]] giorni in più. Mandacelo comunque: ti diciamo subito se è utilizzabile.

**4. Posso vedere come viene prima di ordinare?**
Sì. Facciamo il rendering gratis, anche se poi non ordini.

**5. E se sbaglio qualcosa?**
Prima della produzione ti mandiamo il file da approvare. Da lì in poi non si torna indietro,
quindi guardalo con calma — è il momento in cui si evitano i problemi.

**Le cose che fanno slittare una consegna**, in ordine di frequenza: il file arriva in
formato sbagliato; l'approvazione resta ferma su una scrivania; la quantità cambia dopo
l'ordine; l'indirizzo di consegna non è presidiato il giorno della spedizione.
Quattro cose su cinque non dipendono da noi — e sono tutte evitabili.

Hai un file e vuoi sapere se va bene? Rispondi e allegalo. Ti diciamo in giornata.

Barbara
Prime Balloons

---

# EMAIL 10 — martedì 10 novembre

**Segmento:** Attivi 90 giorni · escludi UnVng6
**Oggetto:** `Carnevale e primi mesi 2027: chi ordina ora sceglie`
**Preview:** `Non è urgenza commerciale. È che a gennaio i colori disponibili sono quelli rimasti.`

Ciao {{ first_name|default:"" }},

so che parlare di febbraio a novembre sembra presto. Ma nel nostro lavoro funziona al
contrario di come sembra.

Chi ordina adesso sceglie tra tutto. Chi ordina a gennaio sceglie tra quello che è rimasto:
i colori più richiesti finiscono, certi formati vanno in attesa, e la personalizzazione
diventa il primo compromesso.

Le date del primo trimestre:

**Carnevale — [[DATA]].** Ordine entro il [[DATA]].
**San Valentino — 14 febbraio.** Ordine entro il [[DATA]].
**Inaugurazioni di primavera.** [[N]] giorni prima dell'apertura.

Cosa conviene bloccare adesso: tutto ciò che è personalizzato con logo o colori tuoi, e le
quantità grandi.
Cosa può aspettare: il materiale standard a catalogo, che teniamo a magazzino.

La settimana prossima ti scrivo di una finestra che apriamo per chi vuole prenotare la
produzione del primo semestre alle condizioni di quest'anno. Se stai già pensando al 2027,
tienila d'occhio.

Intanto, se hai date in mente, rispondi e mandamele. Basta anche "metà febbraio, circa 500
palloncini": lavoriamo anche su previsioni approssimative.

Barbara
Prime Balloons

---

# EMAIL 11 — martedì 17 novembre · TEST

**Segmento:** Attivi 90 giorni · escludi UnVng6
**Oggetto:** `Black Friday, versione nostra: blocchi il 2027 ai prezzi 2026`
**Preview:** `Non svendiamo niente. Ti lasciamo prenotare la produzione prima che aumentino i costi.`

Ciao {{ first_name|default:"" }},

Black Friday è venerdì 27. Non facciamo sconti a pioggia: chi compra da noi non compra
d'impulso, compra perché ha un evento in calendario.

Quindi facciamo una cosa diversa. Da oggi al 27 novembre apriamo una finestra di
prenotazione:

**Blocchi le condizioni 2026** su tutti gli ordini con consegna entro il [[DATA 2027]].
**Priorità in produzione** su quelle commesse, anche se le confermi a marzo.
**Compressore elettrico incluso** su ogni gonfiabile prenotato in questa finestra
[[valore ~€70]].

Come funziona in concreto: mi dici le date che prevedi per il primo semestre e una quantità
di massima. Non paghi adesso e non firmi niente di vincolante — mettiamo per iscritto le
condizioni e le teniamo ferme.

Perché ha senso adesso: i budget si chiudono a dicembre, la produzione si organizza a
novembre, e [[i costi di materiale/trasporto per il 2027 sono già in aumento]].

Perché ha senso per noi: sapere in anticipo cosa produrremo ci permette di non far
aspettare nessuno a febbraio.

[[LINK: aderisci alla finestra →]]  — oppure rispondi con le tue date.

Barbara
Prime Balloons

> **Nota interna:** test dichiarato. Barbara deve confermare quali condizioni bloccare e
> fino a quale data di consegna 2027. Se non conferma, l'email si riduce al compressore
> incluso + priorità di produzione, senza blocco prezzi.

---

# EMAIL 12 — martedì 24 novembre

**Segmento:** AGENZIE + clienti attivi (chi ha ordinato negli ultimi 12 mesi) · escludi UnVng6
**Oggetto:** `Ultimi tre giorni — e una richiesta`
**Preview:** `Mandami il tuo calendario 2027, anche a matita. Ci penso io a ricordarti le scadenze.`

Ciao {{ first_name|default:"" }},

la finestra si chiude venerdì 27. Se vuoi bloccare le condizioni per il primo semestre 2027,
questi sono gli ultimi giorni utili. [[LINK →]]

Ma la cosa che ti chiedo davvero è un'altra, e vale tutto l'anno.

**Mandami il tuo calendario eventi 2027.** Anche a matita, anche solo tre date, anche solo
"a febbraio abbiamo sempre qualcosa".

Cosa ci faccio: te lo tengo io. E prima di ogni scadenza di produzione ti scrivo un
promemoria — non una promozione, proprio un "per la data del [x] dovremmo partire entro
il [y]". Così non sei tu a doverti ricordare i nostri tempi.

È la cosa che i clienti con cui lavoriamo da più tempo apprezzano di più, e onestamente è
anche quella che ci semplifica la vita: sappiamo cosa produrre e quando, e non arriviamo
mai al giorno prima.

Rispondi a questa email con le date che hai. Ci metti due minuti.

Ci risentiamo a gennaio, con il calendario del primo trimestre.
Grazie di aver letto fin qui in queste settimane.

Barbara
Prime Balloons

---

## Riepilogo oggetti e preview — da far approvare a Barbara in blocco

| # | Data | Oggetto | Preview text | Segmento |
|---|---|---|---|---|
| 1 | 8 set | Ripartiamo — e ci presentiamo meglio | Da oggi queste email te le scrivo io, ogni martedì. Ecco cosa aspettarti. | Attivi 90gg |
| 2 | 15 set | Le date entro cui ordinare, da qui a marzo | Tienilo da parte. Ogni anno qualcuno ci chiama tre giorni prima e non possiamo farci niente. | Attivi 90gg |
| 3 | 22 set | Apertura negozio: quello che si vede da fuori | Il primo giorno decide come andrà il primo mese. E si gioca sul marciapiede. | Palloncini |
| 4 | 29 set | Halloween: da oggi hai [[N]] giorni | Non è la festa più grande dell'anno. Ma per chi ha un locale è la più facile da giocare. | Attivi 90gg |
| 5 | 6 ott | Un gonfiabile su misura: quanto ci vuole davvero | Te lo spiego per fasi, con i giorni di ciascuna. Così sai dove si perde tempo. | Gonfiabili |
| 6 | 13 ott | Gli eventi di dicembre si chiudono adesso | A dicembre non si produce più niente. Chi lavora a dicembre ha ordinato a ottobre. | Agenzie |
| 7 | 20 ott | [[Nome evento]]: undici giorni per farcela | Cosa abbiamo tolto, cosa abbiamo tenuto, e perché ha funzionato lo stesso. | Attivi 90gg |
| 8 | 27 ott | Partner Program: come funziona da 10 ordini in su | Non è uno sconto. È un modo diverso di lavorare insieme, che conviene a entrambi. | Agenzie |
| 9 | 3 nov | Minimi, colori, file: le risposte che diamo ogni giorno | Cinque domande che riceviamo sempre. Ti do le risposte una volta per tutte. | Attivi 90gg |
| 10 | 10 nov | Carnevale e primi mesi 2027: chi ordina ora sceglie | Non è urgenza commerciale. È che a gennaio i colori disponibili sono quelli rimasti. | Attivi 90gg |
| 11 | 17 nov | Black Friday, versione nostra: blocchi il 2027 ai prezzi 2026 | Non svendiamo niente. Ti lasciamo prenotare la produzione prima che aumentino i costi. | Attivi 90gg |
| 12 | 24 nov | Ultimi tre giorni — e una richiesta | Mandami il tuo calendario 2027, anche a matita. Ci penso io a ricordarti le scadenze. | Agenzie + attivi |

## Dati da raccogliere da Barbara

**Bloccanti (senza questi non si può inviare)**

- Email 2 e 10 — date limite d'ordine per ogni ricorrenza; tempi del materiale a catalogo
- Email 4 — data limite Halloween; esiste materiale a tema?
- Email 5 e 9 — giorni per progetto, produzione, spedizione; formati file accettati
- Email 11 — quali condizioni bloccare e fino a quale data di consegna 2027

**Non bloccanti (l'email regge anche senza)**

- Email 3 — soglia dell'offerta "+100 palloncini" e anticipo minimo
- Email 6 — data limite dicembre; catalogo agenzie pronto?
- Email 7 — il caso cliente reale (richiedere entro il 6 ottobre)
- Email 8 — dettaglio delle condizioni partner e nome del referente
