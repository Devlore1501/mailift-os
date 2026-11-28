# Post-Call Follow-up (Fathom → messaggio pronto)

## Obiettivo
Ogni call registrata su Fathom (cliente attivo o prospect) diventa, entro
pochi minuti dalla fine, un **messaggio di follow-up pronto da inviare**:
email (oggetto + corpo) + versione WhatsApp + elenco delle promesse fatte in
call. Lorenzo rilegge, corregge le cifre se serve, e invia. **Il tool non
invia mai nulla**: al massimo crea una bozza Gmail.

Tempo target per Lorenzo: da ~10 min di scrittura a ~1 min di review.

## Quando usarlo
- Dopo ogni call esterna (discovery, proposta, review con cliente).
- Su richiesta: "fammi il follow-up della call con X" / "call di oggi".
- Automatico (Modo B): polling ogni ora nelle fasce 9–19 feriali, vedi
  "Automazione" sotto.

Non usarlo per call interne (team Mailift, Fabio): il tool le salta se
riconosce il titolo o se Claude le classifica `interno`.

## Input
| Cosa | Da dove |
|---|---|
| Trascrizione + summary Fathom | **A)** API Fathom via `tools/fathom_client.py` (serve `FATHOM_API_KEY` in `.env`, Fathom → Settings → API Access) **B)** connettore MCP Fathom (`list_meetings` → `get_meeting_transcript` / `get_meeting_summary`) |
| Contesto cliente | `clients/<slug>/README.md` (letto in automatico se il dominio email dell'invitato matcha una cartella) |
| Destinatario | `calendar_invitees` esterni della call; se assente, Claude lo deduce dalla trascrizione, altrimenti la bozza Gmail viene saltata |

## Tool
- [tools/post_call_followup.py](../tools/post_call_followup.py) — genera il follow-up
- [tools/fathom_client.py](../tools/fathom_client.py) — wrapper API Fathom
- [tools/gmail_client.py](../tools/gmail_client.py) → `create_draft` (bozza, non invio)

## Esecuzione

### Percorso A — API Fathom configurata (preferito, deterministico)
```bash
python tools/post_call_followup.py --since 24h --gmail-draft --telegram
```
- Legge tutti i meeting delle ultime 24h, salta quelli già in
  `.tmp/followups/state.json`, genera il follow-up per ciascuno.
- `--recording-id <id>` per una singola call. `--force` per rigenerare.
- `--dry-run` per vedere cosa processerebbe senza chiamare Claude.

### Percorso B — senza API key (via connettore MCP, fatto dall'agente)
1. `list_meetings` (created_after = oggi o ultime 48h) → prendi
   `recording_id`, titolo, invitati.
2. `get_meeting_transcript` + `get_meeting_summary` per la call.
3. Salva transcript e summary in due file nello scratchpad, poi:
   ```bash
   python tools/post_call_followup.py --transcript <t.txt> --summary <s.md> \
     --title "<titolo Fathom>" --date YYYY-MM-DD \
     --attendee "Nome Cognome <email>" [--gmail-draft] [--telegram]
   ```
   Max 3 transcript per giro (sono grandi).

### Output
- `.tmp/followups/<data>_<azienda>.md` (+ `.json` con i campi grezzi)
- Copia in `clients/<slug>/followups/` se il cliente è riconosciuto
- Bozza in Gmail business (`--gmail-draft`) indirizzata all'invitato esterno
- Messaggio Telegram a Lorenzo con la versione WhatsApp (`--telegram`)

### Review di Lorenzo (obbligatoria prima di inviare)
1. Controlla i segnaposto `[CONFERMARE: …]`: le trascrizioni sbagliano i
   numeri, il tool li segnala invece di indovinare.
2. Controlla la sezione "Promesse fatte in call": sono task per Lorenzo, se
   vanno tracciati → `python tools/notion_tasks.py create ...`.
3. Le "Note interne" NON vanno al cliente: restano nel file.
4. Invia da Gmail (bozza) o WhatsApp a mano.

## Regole di stile applicate (nel prompt)
- Italiano, prima persona, tu. Diretto, niente formule da agenzia.
- Prospect: 3–5 punti di recap (situazione, problema, proposta, numeri detti)
  + UN solo next step con data/domanda diretta.
- Cliente attivo: decisioni prese, cosa fa Lorenzo entro quando, cosa serve
  da loro. Niente vendita.
- Solo cifre/impegni realmente detti in call; mai promettere tempistiche non
  discusse (regola CLAUDE.md "MAI FARE").
- Email ≤ ~180 parole, WhatsApp ≤ ~70.

## Automazione (Modo B — da attivare quando c'è la API key)
Opzione 1 — job nello scheduler Telegram esistente
([tools/scheduler.py](../tools/scheduler.py)): aggiungere
`job_post_call_followup` con `CronTrigger(minute=15, hour="9-19", day_of_week="mon-fri")`
che lancia `post_call_followup.py --since 3h --gmail-draft --telegram` via
subprocess. Lo state file evita duplicati anche se il job gira ogni ora.

Opzione 2 — `launchd` sul Mac (indipendente dal bot), stesso comando.

Fino ad allora: trigger manuale in chat ("follow-up call di oggi") → percorso B.

## Edge case e lezioni
- **Numeri in contrasto** nella trascrizione (es. "2.2" vs "600 al mese"):
  il prompt impone `[CONFERMARE: …]` con entrambe le cifre. Verificato sulla
  call Kalishoes del 18/09/2026: senza la regola Claude sceglieva una delle
  due e la spacciava per certa.
- **Multi-brand nella stessa call** (Dante: Kalishoes + Bottegucia): il
  follow-up è indirizzato al cliente principale; l'altro brand finisce in
  "Note interne" come opportunità.
- **Nessun invitato esterno** (call "Impromptu Google Meet"): il destinatario
  viene dedotto dalla trascrizione; senza email la bozza Gmail viene saltata
  e va compilata a mano.
- Modello: `FOLLOWUP_MODEL` in `.env` (default `ANTHROPIC_MODEL` → `claude-sonnet-5`).
  Costo ~1 call Claude per meeting; con `--since 24h` non si riprocessa mai
  la stessa call grazie allo state file.
- L'API Fathom non ha un GET per singolo meeting: `--recording-id` scorre gli
  ultimi 90 giorni (max 10 pagine).
