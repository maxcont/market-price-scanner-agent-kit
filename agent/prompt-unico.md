# Prompt unico da dare all'agent

Voglio che tu generi una piccola applicazione Python + Streamlit chiamata `Market Price Scanner`.

L'obiettivo è cercare prodotti su Subito e Vinted tramite chiamate HTTP GET a endpoint JSON già individuati, normalizzare i risultati e mostrare statistiche di prezzo.

## Requisiti funzionali

L'app deve permettere di:
1. inserire una query di ricerca;
2. scegliere la sorgente: `Subito`, `Vinted`, `Entrambe`;
3. scegliere il numero massimo di risultati;
4. vedere una tabella normalizzata degli annunci;
5. vedere KPI prezzo:
   - numero annunci con prezzo;
   - prezzo minimo;
   - prezzo massimo;
   - prezzo medio;
   - prezzo mediano;
6. aprire il link originale dell'annuncio;
7. scaricare i risultati in CSV.

## Stack

Usa:
- Python 3.11+
- Streamlit
- requests
- pandas
- pydantic o dataclass

## Struttura richiesta

Crea:

```text
app.py
requirements.txt
src/
  models/
    listing.py
  services/
    subito_service.py
    vinted_service.py
    price_stats.py
  ui/
    components.py
tests/
```

## Modello normalizzato

Ogni annuncio deve diventare un oggetto con questi campi:

```python
source: str
title: str
price: float | None
currency: str | None
url: str | None
image_url: str | None
location: str | None
year: int | None
mileage: int | None
published_at: str | None
raw: dict | None
```

## API Subito

Endpoint:

```text
https://hades.subito.it/v1/search/items
```

Esempio query:

```text
https://hades.subito.it/v1/search/items?q=beverly&c=3&r=15&t=s&qso=false&ndo=false&shp=false&urg=false&sort=datedesc&lim=30&start=0
```

Parametri:
- `q`: query utente
- `c`: categoria, default `3`
- `r`: regione, default `15`
- `t=s`
- `qso=false`
- `ndo=false`
- `shp=false`
- `urg=false`
- `sort=datedesc`
- `lim`: limite risultati
- `start=0`

Parsing:
- lista risultati: `ads`
- titolo: `subject`
- descrizione: `body`
- prezzo: cerca in `features` elemento con `uri == "/price"`, poi `values[0].key`
- km: cerca in `features` elemento con `uri == "/mileage_scalar"`, poi `values[0].key`
- anno: cerca in `features` elemento con `uri == "/year"`, poi `values[0].key`
- location: `geo.town.value`, fallback `geo.city.value`, fallback `geo.region.value`
- url: `urls.default`
- immagine: `images[0].cdn_base_url`, fallback `images[0].base_url`
- data pubblicazione: `dates.display_iso8601`

## API Vinted

Endpoint:

```text
https://www.vinted.it/api/v2/catalog/items
```

Esempio query:

```text
https://www.vinted.it/api/v2/catalog/items?page=1&per_page=96&search_text=rayban+wayfarer+uomo&order=relevance
```

Parametri:
- `page=1`
- `per_page`: limite risultati
- `search_text`: query utente
- `order=relevance`

Parsing:
- lista risultati: `items`
- titolo: `title`
- prezzo: `price.amount`
- valuta: `price.currency_code`
- url: `url`
- immagine: `photos[0].url`
- brand: `brand_title`, opzionale
- user login: `user.login`, opzionale

## Robustezza

- Usa timeout HTTP di 15 secondi.
- Usa headers con user-agent standard.
- Gestisci status code diversi da 200.
- Gestisci campi mancanti senza crash.
- Se una sorgente fallisce, mostra warning e continua con l'altra.
- Non usare cookie o token hardcoded.
- Non fare scraping aggressivo.
- Il progetto è per studio/personale.

## UI richiesta

La pagina Streamlit deve avere:
- titolo;
- sidebar con filtri;
- campo query;
- selezione sorgente;
- pulsante cerca;
- metriche prezzo in alto;
- tabella risultati;
- eventuali card con immagine e link;
- download CSV.

## Criterio di accettazione

Alla fine devo poter eseguire:

```bash
pip install -r requirements.txt
streamlit run app.py
```

e usare l'app per cercare un prodotto, vedere risultati Subito/Vinted normalizzati e statistiche di prezzo.
