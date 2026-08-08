# Implementation Notes

## Estrazione prezzo Subito

Subito non mette sempre il prezzo in un campo diretto. Cercare dentro `features`:

```python
next((f for f in features if f.get("uri") == "/price"), None)
```

Poi leggere:

```python
feature["values"][0]["key"]
```

## Calcolo statistiche

Usare solo prezzi numerici validi.

Metriche:
- minimo
- massimo
- media
- mediana
- numero risultati con prezzo

## Possibili miglioramenti futuri

- Salvataggio ricerche.
- Storico prezzi.
- Alert quando compare un prezzo sotto soglia.
- Deduplica annunci.
- Score convenienza basato su prezzo/km/anno.
- Supporto multi-pagina.
- Filtri avanzati per brand/modello.
