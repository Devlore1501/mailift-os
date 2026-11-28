---
name: mailift-context
description: "Mailift session resume. Use when Lorenzo starts a new chat or says: riprendi, contesto, dove eravamo, briefing, aggiornami, cosa c'è da fare. Reads repo state, client READMEs, recent git commits, and open action items to give a full briefing in under 60 seconds."
---

# Mailift Context — Session Resume

Quando Lorenzo usa questo skill (o dice "riprendi", "aggiornami", "dove eravamo", "briefing"), esegui **nell'ordine** questi step:

## Step 1 — Leggi lo stato del repo

Esegui in parallelo:
```bash
# Ultimi commit (cosa è cambiato di recente)
git -C "/Users/lorenzobaretta/workflow ai" log --oneline -10

# Stato working tree (file modificati non committati)
git -C "/Users/lorenzobaretta/workflow ai" status --short
```

## Step 2 — Leggi i README clienti attivi

Leggi in parallelo:
- `clients/bergamo-vini/README.md`
- `clients/le-rive/README.md`
- `clients/riccardo-coach/README.md`

## Step 3 — Leggi le ultime call (se esistono)

Per ogni cliente, leggi il file più recente in `clients/<cliente>/calls/` (ordina per nome, prendi l'ultimo).

## Step 4 — Produci il briefing

Formato output:

```
## 🔄 Briefing Mailift — [data oggi]

### Stato repo
[ultimi 3 commit significativi — cosa è stato fatto di recente]
[file non committati se presenti]

### Clienti — situazione attuale
**Bergamo Vini** (€500 MRR)
→ [ultima call: data | prossimi step dal README]

**Le Rive** (€1.500 MRR)
→ [ultima call: data | prossimi step dal README]

**Riccardo Coach** (€1.000 MRR)
→ [ultima call: data | prossimi step dal README]

### Action items aperti
[lista action items non completati ([ ] ancora aperti) dai README clienti]

### Tool / sistemi attivi
[stato dei sistemi chiave: FB token scade il XX/XX, Google Sheet sync OK, ecc.]

### Suggerimento prossimo step
[una cosa concreta da fare adesso in base al contesto]
```

## Note operative

- Se un README cliente ha "Nessuna call registrata" nei prossimi step, segnalalo come gap da colmare
- Se ci sono action items con deadline passata, evidenziali in 🔴
- Mantieni il briefing sotto le 40 righe — denso, non prolisso
- Parla sempre in italiano
