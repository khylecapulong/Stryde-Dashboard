# STRYDE Campaign Dashboard

Interactive Streamlit dashboard for 1,703 STRYDE marketing campaigns (2023), built from the team's Figma design.

## Folder layout
```
stryde_app/
├── app.py                    # data loading, KPI maths, page layout
├── requirements.txt
├── .streamlit/config.toml    # dark theme
├── data/cleaned_marketing_campaign_data.csv
├── assets/funnel/            # the team's funnel SVGs (v1 + v2 of each layer, used for the wave animation)
└── sections/                 # one file per part of the page
    ├── shell.py              # fixed gradient background, top nav, filter sidebar
    ├── glass.py              # shared glass style (rim + sheen) for every card
    ├── key_metrics.py
    ├── funnel.py
    ├── seasonality.py
    ├── theme_strength.py
    ├── ranking.py
    └── home.py               # Home page placeholder: build it here
```

## Run it in VS Code
1. Open the `stryde_app` folder in VS Code.
2. In the terminal: `pip install -r requirements.txt` then `streamlit run app.py`
3. The dashboard opens at http://localhost:8501

## Put it online (Streamlit Community Cloud)
Push the folder to GitHub, go to share.streamlit.io, create an app, pick the repo and `app.py`.

## Notes
- Font: Archivo, loaded from Google Fonts (needs internet).
- KPIs are calculated from summed totals, not averages of campaign rates.
- Campaign ranking only includes campaigns with at least $1,000 in spend.
