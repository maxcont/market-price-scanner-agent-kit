# Project Brief

Devi creare una piccola applicazione Python + Streamlit per confrontare prezzi di prodotti trovati tramite API di marketplace.

## Sorgenti

1. Subito
2. Vinted

Le API sono chiamate HTTP GET che restituiscono JSON. L'app deve avere adapter separati per ogni sorgente.

## Funzionalità principali

- Input testuale query prodotto.
- Selectbox sorgente: Subito, Vinted, Entrambe.
- Parametri semplici:
  - numero risultati;
  - prezzo minimo/massimo;
  - regione/categoria per Subito, se configurabile;
  - ordinamento.
- Tabella risultati normalizzata.
- KPI:
  - numero annunci validi;
  - prezzo minimo;
  - prezzo massimo;
  - prezzo medio;
  - prezzo mediano.
- Visualizzazione link annuncio.
- Export CSV.

## Vincoli

- Mantieni il codice semplice.
- Non creare architetture complesse.
- Separare però:
  - chiamate API;
  - normalizzazione dati;
  - UI Streamlit;
  - calcolo statistiche.
- Gestire campi mancanti senza crash.
- Loggare errori in modo leggibile.
