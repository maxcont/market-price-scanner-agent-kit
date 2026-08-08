# Agent Rules

## Regole generali

- Prima implementa una versione funzionante minima.
- Non over-engineering.
- Preferisci codice leggibile a soluzioni astratte.
- Ogni funzione deve avere uno scopo chiaro.
- Non inserire credenziali o cookie hardcoded.
- Se una API richiede header/cookie, usare `.env` o variabili configurabili.

## Regole tecniche

- Usa adapter separati:
  - `subito_service.py`
  - `vinted_service.py`
- Usa un modello normalizzato comune:
  - title
  - price
  - currency
  - source
  - location
  - year
  - mileage
  - image_url
  - url
  - published_at
- Usa `pandas` per statistiche e tabella.
- Usa `pydantic` o dataclass per rappresentare il risultato normalizzato.
- Gestisci timeout HTTP.
- Gestisci response non 200.
- Non bloccare l'app se una sorgente fallisce: mostra warning.

## Criteri di completamento

La feature è completa quando:
- l'app parte con `streamlit run app.py`;
- una ricerca su Subito ritorna risultati;
- una ricerca su Vinted ritorna risultati;
- i risultati vengono normalizzati;
- sono visibili prezzo medio/min/max/mediana;
- è possibile aprire gli annunci;
- è possibile scaricare CSV.
