# Tool archiviati — 2026-11-28

Script non più in uso o da usare una volta sola. Nessun workflow attivo li richiama.
Per riusarne uno, rimettilo in `tools/` (gli import puntano a `tools/`).

| Tool | Perché è archiviato |
|---|---|
| `inbox_triage.py`, `classify_emails.py` | Triage email disattivato (vedi `workflows/_archivio/LEGGIMI.md`) |
| `cleanup_notion_categories.py` | Pulizia una tantum di Tasks_Mailift |
| `create_322_bank.py`, `create_322_cbo.py`, `create_322_cbo3.py`, `create_322_draft.py`, `create_322_single.py` | Varianti una tantum per creare la campagna "322" su Meta |
| `fb_restore_archived.py` | Ripristino una tantum di annunci archiviati |
| `swap_images_and_live.py`, `watch_unblock_swap.py` | Coppia usa e getta per cambiare le immagini degli annunci |
| `simula_creative.py`, `simula_visitatori.py` | Simulazioni di test |
| `process_inbox.sh` | Archiviato il 28/11/2026: creava autofatture reali su FiC da ogni file in `inbox/`, senza controllo duplicati. Sostituito da `monthly_autofatture.py` (solo piano) + webapp |
