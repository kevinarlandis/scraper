import streamlit as st
import pandas as pd
from scraper import scrape_site
from analyse import analyse_data
from database import init_db, save_prices, get_price_history
from alerts import check_price_drops

# Initialise la base de données
init_db()

st.title("📊 Dashboard d'Analyse de Prix (Polyvalent)")
st.markdown("Scrape les données depuis plusieurs sites e-commerce.")

url = st.text_input("URL à scraper", "http://books.toscrape.com/catalogue/page-1.html")
max_pages = st.number_input("Nombre de pages à scraper", min_value=1, value=1)

if st.button("Lancer le Scraping"):
    with st.spinner("Scraping en cours..."):
        try:
            df = scrape_site(url, max_pages)
            if df.empty:
                st.error("Aucune donnée scrapée. Vérifie l'URL ou ajoute le site dans la configuration.")
            else:
                st.success(f"Scraping terminé ! {len(df)} produits trouvés sur {df['site'].iloc[0]}.")
                st.dataframe(df)

                # Sauvegarde les prix dans la base de données
                save_prices(df)
                st.success("Prix sauvegardés dans la base de données.")

                # Analyse des données
                stats = analyse_data(df)

                # Affichage des statistiques
                st.subheader("Statistiques")
                col1, col2, col3, col4, col5 = st.columns(5)
                col1.metric("Nombre de produits", stats['nb_products'])
                col2.metric("Prix moyen", f"{stats['prix_moyen']:.2f} €")
                col3.metric("Prix médian", f"{stats['prix_median']:.2f} €")
                col4.metric("Prix minimum", f"{stats['prix_min']:.2f} €")
                col5.metric("Prix maximum", f"{stats['prix_max']:.2f} €")

                # Affichage des graphiques
                st.subheader("Visualisations")
                st.image("graphs/price_distribution.png", caption="Distribution des Prix")
                st.image("graphs/price_boxplot.png", caption="Boxplot des Prix")
                st.image("graphs/top_10_cheap.png", caption="Top 10 des Produits les Moins Chers")
                st.image("graphs/top_10_expensive.png", caption="Top 10 des Produits les Plus Chers")

                # Affichage des tops 10
                st.subheader("Top 10 des Produits les Moins Chers")
                st.dataframe(stats['top_10_cheap'])

                st.subheader("Top 10 des Produits les Plus Chers")
                st.dataframe(stats['top_10_expensive'])

                # Vérifie les baisses de prix
                if st.button("Vérifier les baisses de prix"):
                    check_price_drops()
                    st.success("Vérification des baisses de prix terminée.")

                # Téléchargement des données
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Télécharger les données en CSV",
                    data=csv,
                    file_name='produits_scrapes.csv',
                    mime='text/csv'
                )

        except Exception as e:
            st.error(f"Erreur : {e}")