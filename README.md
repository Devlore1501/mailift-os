# workflow ai — repo operativo Mailift

Framework **WAT** (Workflows · Agents · Tools): i workflow dicono *cosa* fare,
l'agente decide *quando*, gli script fanno il lavoro. Le istruzioni canoniche per
gli agenti stanno in **[Claude.md](Claude.md)** (`AGENTS.md` è un link a quel file:
una sola fonte di verità).

## Mappa delle cartelle

### Il framework
| Cartella | Cosa contiene |
|---|---|
| `workflows/` | SOP in markdown — le istruzioni operative (11 file) |
| `tools/` | 88 script Python deterministici — vedi **[tools/README.md](tools/README.md)** |
| `tests/` | Test della pipeline |
| `knowledge/` | Knowledge base Mailift: posizionamento, listino, copy sito, voice of customer |
| `clients/` | Un README di contesto + trascrizioni call per ogni cliente (33 cartelle) |

### Progetti web
| Cartella | Cosa contiene |
|---|---|
| `landing/` | Landing e opt-in page Mailift (HTML statico) + `speedlab/` per i test di velocità |
| `quiz-to-customer/` | App quiz/survey — **repo git separato**, ha il suo `node_modules` |
| `webapp/` | Webapp interna (backend FastAPI + frontend) |
| `workers/` | Cloudflare Worker: proxy form GHL |

### Dati e materiali
| Cartella | Cosa contiene |
|---|---|
| `data/` | DB creative SQLite + asset immagine. **Rigenerabile**: `python tools/pipeline.py run all` |
| `inbox/` | Estratti conto da processare (gitignored, dati sensibili) |
| `creative/` | Creative in lavorazione |
| `tokens/` | Token OAuth (gitignored — **mai committare**) |
| `hormozi/` | Libreria PDF Alex Hormozi (~160MB, fuori da git) |
| `slide-vendita-corso/` | Slide corso vendita (~680MB, fuori da git) |
| `graphify-out/` | Knowledge graph — `graphify query "<domanda>"`, rigenerabile |
| `.tmp/` | File temporanei, **tutto disposabile** |
| `_to_delete/` | Quarantena del riordino: da svuotare a mano — vedi [`_to_delete/LEGGIMI.md`](_to_delete/LEGGIMI.md) |

## Comandi che uso più spesso

```bash
# Processare una trascrizione call
python tools/process_call.py <cliente> <file-trascrizione.txt>
git add clients/ && git commit -m "Call <cliente> YYYY-MM-DD" && git push

# Rigenerare il database creative
python tools/pipeline.py run all

# Task Notion
python tools/notion_tasks.py list

# Interrogare il knowledge graph
graphify query "<domanda>"
```

## Segreti
Tutte le chiavi stanno in `.env` (modello: `.env.example`). I token OAuth in
`tokens/`, `credentials.json`, `token.json`. Tutto gitignored: non spostare
credenziali altrove.
