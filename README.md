# Market Price Scanner

Applicazione semplice in Streamlit per cercare prodotti su Subito e Vinted, normalizzare i risultati e calcolare statistiche di prezzo.

## Obiettivo

L'app deve permettere di:
- scegliere la sorgente dati: Subito, Vinted o entrambe;
- inserire una query di ricerca;
- visualizzare risultati in tabella/card;
- calcolare prezzo minimo, massimo, medio e mediano;
- filtrare per prezzo, anno, km, località, brand, se disponibili;
- aprire il link originale dell'annuncio;
- esportare i risultati in CSV.

## Stack consigliato

- Python 3.11+
- Streamlit
- requests/httpx
- pandas
- pydantic

## Comando previsto

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Nota importante

Il progetto è a scopo di studio/personale. L'agent deve evitare scraping aggressivo, rispettare limiti, timeout, user-agent chiaro e gestire errori/rate limit.
