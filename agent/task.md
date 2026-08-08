# Task per l'Agent

Crea una app Streamlit chiamata `Market Price Scanner`.

## Step 1 - Setup progetto

Crea questi file:
- `app.py`
- `src/models/listing.py`
- `src/services/subito_service.py`
- `src/services/vinted_service.py`
- `src/services/price_stats.py`
- `src/ui/components.py`

## Step 2 - Modello dati

Crea un modello `Listing` con campi:

- `source: str`
- `title: str`
- `price: float | None`
- `currency: str | None`
- `url: str | None`
- `image_url: str | None`
- `location: str | None`
- `year: int | None`
- `mileage: int | None`
- `published_at: str | None`
- `raw: dict | None`

## Step 3 - Adapter Subito

Implementa una funzione:

```python
search_subito(query: str, limit: int = 30, region: str = "15", category: str = "3") -> list[Listing]
```

URL base di esempio:

```text
https://hades.subito.it/v1/search/items
```

Parametri base:
- q
- c
- r
- t=s
- qso=false
- ndo=false
- shp=false
- urg=false
- sort=datedesc
- lim
- start=0

Dal JSON Subito:
- risultati in `ads`
- titolo da `subject`
- prezzo da feature con `uri == "/price"`
- km da feature con `uri == "/mileage_scalar"`
- anno da feature con `uri == "/year"`
- location da `geo.town.value`, fallback city/region
- url da `urls.default`
- immagine da `images[0].cdn_base_url` oppure `base_url`
- data da `dates.display_iso8601`

## Step 4 - Adapter Vinted

Implementa una funzione:

```python
search_vinted(query: str, limit: int = 96) -> list[Listing]
```

URL base di esempio:

```text
https://www.vinted.it/api/v2/catalog/items
```

Parametri base:
- page=1
- per_page=limit
- search_text=query
- order=relevance

Dal JSON Vinted:
- risultati in `items`
- titolo da `title`
- prezzo da `price.amount`
- valuta da `price.currency_code`
- url da `url`
- immagine da `photos[0].url`
- brand da `brand_title`, se utile nel titolo o in colonna extra
- utente da `user.login`, opzionale

## Step 5 - Statistiche

Crea funzione:

```python
calculate_price_stats(listings: list[Listing]) -> dict
```

Deve ignorare i risultati senza prezzo e restituire:
- count
- min_price
- max_price
- avg_price
- median_price

## Step 6 - UI Streamlit

La UI deve avere:
- titolo app
- input query
- selectbox sorgente: Subito, Vinted, Entrambe
- slider limit
- pulsante Cerca
- KPI con metriche prezzo
- tabella risultati
- card opzionali con immagine, titolo, prezzo, luogo e link
- download CSV

## Step 7 - Robustezza

- Se non ci sono risultati, mostra messaggio.
- Se una chiamata fallisce, mostra warning e continua.
- Aggiungi timeout 15 secondi.
- Aggiungi user-agent configurabile.
