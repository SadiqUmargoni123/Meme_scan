import requests
from tkinter import *
from tkinter import ttk
from plyer import notification

# ==============================
# Default Filters (editable in UI)
# ==============================
DEFAULT_MIN_VOLUME = 50000
DEFAULT_MIN_CHANGE = 20
DEFAULT_BLOCKCHAIN = ""  # leave empty for all

# ==============================
# Fetch trending memecoins
# ==============================
def get_trending():
    try:
        url = "https://api.dexscreener.com/latest/dex/trending"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json().get("pairs", [])
    except:
        return []
    return []

# ==============================
# Notify user
# ==============================
def notify(coin):
    name = coin['baseToken']['name']
    symbol = coin['baseToken']['symbol']
    price = coin['priceUsd']
    notification.notify(
        title=f"🔥 Trending Coin: {name} ({symbol})",
        message=f"Price: ${price}\nDEX: {coin['dexId']}",
        timeout=10
    )

# ==============================
# Check filters
# ==============================
def passes_filters(coin, min_vol, min_change, blockchain_filter):
    try:
        volume = float(coin['volume']['h24'])
        price_change = float(coin['priceChange']['h24'])
        blockchain = coin['baseToken']['chainId'].lower()
        if volume < min_vol or price_change < min_change:
            return False
        if blockchain_filter and blockchain_filter.lower() not in blockchain:
            return False
        return True
    except:
        return False

# ==============================
# Update table
# ==============================
def update_ui():
    trending = get_trending()
    min_vol = float(min_volume_entry.get())
    min_change = float(min_change_entry.get())
    blockchain_filter = blockchain_entry.get().strip()
    for coin in trending:
        token = coin['baseToken']['address']
        if token not in seen_coins and passes_filters(coin, min_vol, min_change, blockchain_filter):
            seen_coins.add(token)
            # Notification
            notify(coin)
            # Add to UI table
            tree.insert("", "end", values=(
                coin['baseToken']['name'],
                coin['baseToken']['symbol'],
                f"${coin['priceUsd']}",
                f"${coin['volume']['h24']}",
                f"{coin['priceChange']['h24']}%",
                coin['dexId']
            ))
    root.after(60000, update_ui)  # every 60 sec

# ==============================
# Build UI
# ==============================
root = Tk()
root.title("🔥 Trending Memecoin Tracker")
root.geometry("950x550")
root.configure(bg="#1e1e2f")

style = ttk.Style()
style.configure("Treeview", background="#2e2e3e", foreground="white", fieldbackground="#2e2e3e", rowheight=25)
style.configure("Treeview.Heading", background="#444466", foreground="white", font=("Helvetica", 12, "bold"))

# Table
tree = ttk.Treeview(root, columns=("Name", "Symbol", "Price", "Volume", "Change", "DEX"), show='headings')
tree.heading("Name", text="Name")
tree.heading("Symbol", text="Symbol")
tree.heading("Price", text="Price")
tree.heading("Volume", text="24h Volume")
tree.heading("Change", text="24h % Change")
tree.heading("DEX", text="DEX")
tree.pack(expand=True, fill=BOTH, padx=20, pady=20)

# Filters Frame
filter_frame = Frame(root, bg="#1e1e2f")
filter_frame.pack(fill=X, padx=20)

Label(filter_frame, text="Min Volume:", bg="#1e1e2f", fg="white").pack(side=LEFT, padx=(0,5))
min_volume_entry = Entry(filter_frame)
min_volume_entry.insert(0, str(DEFAULT_MIN_VOLUME))
min_volume_entry.pack(side=LEFT, padx=(0,15))

Label(filter_frame, text="Min % Change:", bg="#1e1e2f", fg="white").pack(side=LEFT, padx=(0,5))
min_change_entry = Entry(filter_frame)
min_change_entry.insert(0, str(DEFAULT_MIN_CHANGE))
min_change_entry.pack(side=LEFT, padx=(0,15))

Label(filter_frame, text="Blockchain Filter:", bg="#1e1e2f", fg="white").pack(side=LEFT, padx=(0,5))
blockchain_entry = Entry(filter_frame)
blockchain_entry.insert(0, DEFAULT_BLOCKCHAIN)
blockchain_entry.pack(side=LEFT, padx=(0,15))

# ==============================
# Start tracker
# ==============================
seen_coins = set()
update_ui()

root.mainloop()