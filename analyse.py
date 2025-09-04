import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def clean_data(df):
    """Nettoie les données en supprimant les doublons et les prix aberrants."""
    df = df.drop_duplicates()
    df = df[df['price'] > 0]  # Supprime les prix négatifs ou nuls
    return df

def generate_statistics(df):
    """Génère des statistiques avancées sur les prix."""
    stats = {
        'nb_products': len(df),
        'prix_moyen': df['price'].mean(),
        'prix_median': df['price'].median(),
        'prix_min': df['price'].min(),
        'prix_max': df['price'].max(),
        'ecart_type': df['price'].std(),
        'top_10_cheap': df.nsmallest(10, 'price'),
        'top_10_expensive': df.nlargest(10, 'price'),
    }
    return stats

def plot_price_distribution(df, output_dir='graphs'):
    """Génère des graphiques sur la distribution des prix."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Histogramme des prix
    plt.figure(figsize=(10, 6))
    sns.histplot(df['price'], bins=20, kde=True)
    plt.title("Distribution des Prix")
    plt.xlabel("Prix (€)")
    plt.ylabel("Nombre de Produits")
    plt.savefig(f'{output_dir}/price_distribution.png')
    plt.close()

    # Boxplot des prix
    plt.figure(figsize=(10, 6))
    sns.boxplot(x=df['price'])
    plt.title("Boxplot des Prix")
    plt.xlabel("Prix (€)")
    plt.savefig(f'{output_dir}/price_boxplot.png')
    plt.close()

    # Top 10 des produits les moins chers
    plt.figure(figsize=(12, 6))
    df.nlargest(10, 'price').plot.barh(x='title', y='price', legend=False)
    plt.title("Top 10 des Produits les Plus Chers")
    plt.xlabel("Prix (€)")
    plt.tight_layout()
    plt.savefig(f'{output_dir}/top_10_expensive.png')
    plt.close()

    # Top 10 des produits les moins chers
    plt.figure(figsize=(12, 6))
    df.nsmallest(10, 'price').plot.barh(x='title', y='price', legend=False)
    plt.title("Top 10 des Produits les Moins Chers")
    plt.xlabel("Prix (€)")
    plt.tight_layout()
    plt.savefig(f'{output_dir}/top_10_cheap.png')
    plt.close()

def analyse_data(df, output_dir='graphs'):
    """Analyse les données et génère des statistiques et graphiques."""
    df = clean_data(df)
    stats = generate_statistics(df)
    plot_price_distribution(df, output_dir)

    return stats

# Exemple d'utilisation
if __name__ == "__main__":
    # Exemple de DataFrame (à remplacer par tes données réelles)
    data = {
        'title': ['Produit 1', 'Produit 2', 'Produit 3', 'Produit 4', 'Produit 5'],
        'price': [10.99, 25.50, 5.99, 100.00, 15.25],
        'page': [1, 1, 1, 1, 1],
        'site': ['books.toscrape.com'] * 5
    }
    df = pd.DataFrame(data)
    stats = analyse_data(df)
    print("Statistiques :")
    for key, value in stats.items():
        if key in ['top_10_cheap', 'top_10_expensive']:
            print(f"\n{key}:")
            print(value)
        else:
            print(f"{key}: {value}")