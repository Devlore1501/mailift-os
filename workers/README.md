# ghl-form-proxy — proxy form nativo → GHL API

Sostituisce l'iframe del form GHL sulla landing `mailift.com/optin-calcolatore-page`
con un **form nativo** che invia i dati a GHL via API attraverso questo Worker.

## Perché
- L'iframe cross-origin (`go.mailift.com/widget/form/…`) si rompeva nel browser
  in-app di Instagram → **25% di errori JS su iOS** (fonte: Microsoft Clarity).
- L'iframe impediva di sparare il pixel Meta `Lead` sulla pagina → Meta
  ottimizzava alla cieca. Col form nativo il `Lead` parte lato client.
- Il token GHL resta **server-side** nel Worker, mai nel codice pubblico.

## Componenti
- `ghl-form-proxy.js` — il Worker (Contacts Upsert API di GHL).
- `wrangler.toml` — config deploy.
- `../landing/optin-calcolatore.html` — la landing col form nativo (blocco custom code GHL).

## Deploy (una volta)

```bash
npm i -g wrangler          # se non già installato
cd workers
wrangler login             # autorizza Cloudflare
wrangler secret put GHL_API_KEY        # incolla il pit-... (stesso di tools/ghl_client.py, scope contacts.write)
wrangler secret put GHL_LOCATION_ID    # incolla l'ID location GHL Mailift
wrangler deploy
```

Copia l'URL restituito (es. `https://ghl-form-proxy.xxxx.workers.dev`).

## Collega la landing
In `landing/optin-calcolatore.html`, in fondo, imposta:
- `PROXY` = l'URL del Worker
- `NEXT`  = lo step post-submit (verifica in GHL → Form → Settings → On Submit; probabile `/quiz`)

Poi incolla il contenuto del file nel blocco **Custom Code** della pagina GHL
(al posto del vecchio blocco con l'`<iframe>` e lo script `form_embed.js`).

## Automazioni GHL
Il contatto viene creato/aggiornato con il tag **`calcolatore-optin`**.
Aggancia il tuo workflow (quello che prima scattava sul "form submitted")
al trigger **Contact Tag = `calcolatore-optin`**, così non perdi nulla.

Custom field mappato:
- "Per chi stai richiedendo l'analisi?" → id `7vu3LbWcBBphr9Q4LiOE`
  (valori: `Per il mio brand Ecommerce` | `Per i miei clienti`).

## Test rapido dopo il deploy
```bash
curl -X POST https://ghl-form-proxy.xxxx.workers.dev \
  -H 'Content-Type: application/json' \
  -d '{"full_name":"Test Prova","email":"test+proxy@mailift.com","phone":"+39 333 1112223","per_chi":"Per il mio brand Ecommerce"}'
# atteso: {"ok":true}  → poi verifica il contatto in GHL
```

## Anti-spam
Senza reCAPTCHA il form nativo usa un **honeypot** (`website`): i bot lo
compilano e il Worker li scarta in silenzio. Se dovessi vedere spam vero,
aggiungi Cloudflare Turnstile (token verificato nel Worker prima dell'upsert).
