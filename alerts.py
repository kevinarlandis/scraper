import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from database import get_price_history

def send_email_alert(product_title, site, old_price, new_price, recipient_email):
    """Envoie une alerte par email quand un prix baisse."""
    sender_email = "ton_email@gmail.com"
    password = "ton_mot_de_passe"  # Utilise un mot de passe d'application si Gmail

    message = MIMEMultipart()
    message['From'] = sender_email
    message['To'] = recipient_email
    message['Subject'] = f"🔥 Alerte Prix : {product_title}"

    body = f"""
    Bonjour,

    Le prix du produit "{product_title}" sur {site} a baissé !

    Ancien prix : {old_price} €
    Nouveau prix : {new_price} €

    Cordialement,
    Ton Bot de Scraping
    """
    message.attach(MIMEText(body, 'plain'))

    with smtplib.SMTP('smtp.gmail.com', 587) as server:
        server.starttls()
        server.login(sender_email, password)
        server.send_message(message)

def check_price_drops():
    """Vérifie les baisses de prix et envoie des alertes."""
    conn = sqlite3.connect('prices.db')
    cursor = conn.cursor()

    # Récupère les derniers prix pour chaque produit
    cursor.execute('''
        SELECT title, site, price, date
        FROM (
            SELECT title, site, price, date,
                   ROW_NUMBER() OVER (PARTITION BY title, site ORDER BY date DESC) as rn
            FROM products
        )
        WHERE rn <= 2
        ORDER BY title, site, date DESC
    ''')

    price_history = cursor.fetchall()
    conn.close()

    # Compare les prix
    products = {}
    for title, site, price, date in price_history:
        if (title, site) not in products:
            products[(title, site)] = []
        products[(title, site)].append((price, date))

    for (title, site), prices in products.items():
        if len(prices) >= 2:
            old_price, old_date = prices[1]
            new_price, new_date = prices[0]
            if new_price < old_price:
                print(f"Prix baissé pour {title} sur {site} : {old_price} € → {new_price} €")
                send_email_alert(title, site, old_price, new_price, "client@example.com")

# Exemple d'utilisation
if __name__ == "__main__":
    check_price_drops()