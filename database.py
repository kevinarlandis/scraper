import sqlite3
from datetime import datetime

def init_db():
    """Initialise la base de données."""
    conn = sqlite3.connect('prices.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            site TEXT NOT NULL,
            price REAL NOT NULL,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_prices(df):
    """Sauvegarde les prix dans la base de données."""
    conn = sqlite3.connect('prices.db')
    cursor = conn.cursor()

    for _, row in df.iterrows():
        cursor.execute('''
            INSERT INTO products (title, site, price, date)
            VALUES (?, ?, ?, ?)
        ''', (row['title'], row['site'], row['price'], datetime.now()))

    conn.commit()
    conn.close()

def get_price_history(title, site):
    """Récupère l'historique des prix pour un produit."""
    conn = sqlite3.connect('prices.db')
    cursor = conn.cursor()

    cursor.execute('''
        SELECT date, price FROM products
        WHERE title = ? AND site = ?
        ORDER BY date
    ''', (title, site))

    history = cursor.fetchall()
    conn.close()
    return history

# Exemple d'utilisation
if __name__ == "__main__":
    init_db()
    # Exemple de DataFrame (à remplacer par tes données réelles)
    data = {
        'title': ['Produit 1', 'Produit 2'],
        'price': [10.99, 25.50],
        'site': ['books.toscrape.com', 'books.toscrape.com']
    }
    df = pd.DataFrame(data)
    save_prices(df)

    history = get_price_history('Produit 1', 'books.toscrape.com')
    print("Historique des prix pour 'Produit 1':")
    for date, price in history:
        print(f"{date}: {price} €")