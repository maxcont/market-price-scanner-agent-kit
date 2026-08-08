# API Examples

## Subito

```text
GET https://hades.subito.it/v1/search/items?q=beverly&c=3&r=15&t=s&qso=false&ndo=false&shp=false&urg=false&sort=datedesc&lim=30&start=0
```

Campi importanti:
- `ads[]`
- `ads[].subject`
- `ads[].features`
- `ads[].geo`
- `ads[].urls.default`
- `ads[].images`
- `ads[].dates`

## Vinted

```text
GET https://www.vinted.it/api/v2/catalog/items?page=1&per_page=96&search_text=rayban+wayfarer+uomo&order=relevance
```

Campi importanti:
- `items[]`
- `items[].title`
- `items[].price.amount`
- `items[].price.currency_code`
- `items[].url`
- `items[].photos[0].url`
- `items[].brand_title`
