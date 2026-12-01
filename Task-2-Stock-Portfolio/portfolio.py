import csv
import os
import glob
from datetime import datetime

# Built-in reference market prices (USD) for popular S&P 500 tickers
REFERENCE_PRICES = {
    "AAPL": 228.50,
    "MSFT": 425.20,
    "GOOGL": 176.80,
    "GOOG": 178.10,
    "AMZN": 205.40,
    "TSLA": 342.00,
    "NVDA": 141.60,
    "META": 585.30,
    "NFLX": 820.10,
    "AMD": 148.90,
    "INTC": 24.30,
    "ADBE": 512.40,
    "CRM": 324.70,
    "ORCL": 184.20,
    "CSCO": 58.60,
    "IBM": 221.90,
    "QCOM": 165.40,
    "AVGO": 172.80,
    "JPM": 244.10,
    "BAC": 46.30,
    "V": 310.50,
    "MA": 524.80,
    "WMT": 91.20,
    "COST": 962.00,
    "DIS": 115.40,
    "NKE": 78.90,
    "JNJ": 154.70,
    "PFE": 26.40,
    "XOM": 118.60,
    "CVX": 156.20,
}


def load_sp500_metadata():
    """
    Loads company names and GICS sectors from any S&P 500 CSV file in the directory
    (excluding portfolio_summary.csv).
    """
    metadata = {}
    csv_files = [
        f for f in glob.glob("*.csv")
        if os.path.basename(f).lower() != "portfolio_summary.csv"
    ]

    for csv_file in csv_files:
        try:
            with open(csv_file, mode="r", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                if not reader.fieldnames:
                    continue

                headers = {h.strip().lower(): h for h in reader.fieldnames}
                symbol_col = headers.get("symbol") or headers.get("ticker")
                security_col = headers.get("security") or headers.get("company") or headers.get("name")
                sector_col = headers.get("gics sector") or headers.get("sector")

                if symbol_col:
                    for row in reader:
                        sym = row.get(symbol_col, "").strip().upper()
                        if sym:
                            metadata[sym] = {
                                "security": row.get(security_col, sym).strip() if security_col else sym,
                                "sector": row.get(sector_col, "N/A").strip() if sector_col else "N/A",
                            }
            if metadata:
                print(f"[Info] Loaded {len(metadata)} S&P 500 tickers from '{csv_file}'.")
                break
        except Exception as e:
            print(f"[Warning] Could not read '{csv_file}': {e}")

    return metadata


def get_positive_float(prompt):
    """Prompts the user until a valid positive floating-point number is entered."""
    while True:
        try:
            value = float(input(prompt).strip())
            if value <= 0:
                print("[!] Please enter a number greater than 0.")
                continue
            return value
        except ValueError:
            print("[!] Invalid numeric input. Please enter a valid number.")


def collect_portfolio_entries(sp500_meta, market_prices):
    """Collects stock holdings from user input and stores them in a dictionary."""
    portfolio = {}

    print("\n" + "=" * 72)
    print("STOCK PORTFOLIO PERFORMANCE TRACKER".center(72))
    print("=" * 72)
    print("Sample Tickers with Live Reference Prices:", ", ".join(sorted(list(market_prices.keys())[:10])))
    print("Type 'DONE' as the ticker symbol when finished adding stocks.\n")

    while True:
        ticker = input("Enter Stock Ticker Symbol (or 'DONE'): ").strip().upper()

        if ticker == "DONE":
            if not portfolio:
                print("[!] Portfolio is empty. Please add at least one stock first.")
                continue
            break

        if not all(c.isalpha() or c == "." for c in ticker) or len(ticker) > 10:
            print("[!] Invalid ticker symbol. Example: AAPL, TSLA, BRK.B.")
            continue

        if ticker in sp500_meta:
            company_name = sp500_meta[ticker]["security"]
            sector = sp500_meta[ticker]["sector"]
            print(f"[✓] Verified S&P 500 Stock: {company_name} ({sector})")
        else:
            company_name = ticker
            sector = "Custom / Non-S&P 500"
            print(f"[i] '{ticker}' is not in the S&P 500 CSV list; recording as custom ticker.")

        quantity = get_positive_float(f"Enter Share Quantity for {ticker}: ")
        buy_price = get_positive_float(f"Enter Buy Price per Share for {ticker} ($): ")

        if ticker in market_prices:
            current_price = market_prices[ticker]
            print(f"[+] Current Market Price for {ticker}: ${current_price:.2f}")
        else:
            current_price = get_positive_float(f"Enter Current Market Price for {ticker} ($): ")
            market_prices[ticker] = current_price

        if ticker in portfolio:
            existing = portfolio[ticker]
            total_shares = existing["quantity"] + quantity
            weighted_buy = (
                (existing["quantity"] * existing["buy_price"]) + (quantity * buy_price)
            ) / total_shares
            portfolio[ticker]["quantity"] = total_shares
            portfolio[ticker]["buy_price"] = weighted_buy
            portfolio[ticker]["current_price"] = current_price
        else:
            portfolio[ticker] = {
                "security": company_name,
                "sector": sector,
                "quantity": quantity,
                "buy_price": buy_price,
                "current_price": current_price,
            }

        print(f"-> Recorded {ticker} successfully.\n")

    return portfolio


def analyze_and_export(portfolio, output_filename="portfolio_summary.csv"):
    """Computes portfolio metrics, displays a formatted table, and writes to CSV."""
    rows = []
    total_invested = 0.0
    total_current_value = 0.0

    for ticker, data in portfolio.items():
        qty = data["quantity"]
        buy_price = data["buy_price"]
        curr_price = data["current_price"]

        invested = qty * buy_price
        current_val = qty * curr_price
        gain_loss = current_val - invested
        pct_change = (gain_loss / invested) * 100 if invested > 0 else 0.0

        total_invested += invested
        total_current_value += current_val

        rows.append({
            "Ticker": ticker,
            "Company": data["security"],
            "Sector": data["sector"],
            "Shares": round(qty, 4),
            "Buy_Price": round(buy_price, 2),
            "Current_Price": round(curr_price, 2),
            "Invested_Capital": round(invested, 2),
            "Current_Value": round(current_val, 2),
            "Gain_Loss_USD": round(gain_loss, 2),
            "Gain_Loss_Pct": round(pct_change, 2),
        })

    total_gain_loss = total_current_value - total_invested
    total_pct_change = (total_gain_loss / total_invested) * 100 if total_invested > 0 else 0.0

    print("\n" + "=" * 105)
    print("PORTFOLIO VALUATION & PERFORMANCE SUMMARY".center(105))
    print("=" * 105)
    header = (
        f"{'Ticker':<8} {'Company':<22} {'Shares':>8} {'Buy ($)':>9} {'Curr ($)':>9} "
        f"{'Invested ($)':>13} {'Value ($)':>13} {'P/L ($)':>10} {'P/L (%)':>8}"
    )
    print(header)
    print("-" * 105)

    for r in rows:
        short_name = (r["Company"][:19] + "...") if len(r["Company"]) > 22 else r["Company"]
        print(
            f"{r['Ticker']:<8} {short_name:<22} {r['Shares']:>8.2f} {r['Buy_Price']:>9.2f} {r['Current_Price']:>9.2f} "
            f"{r['Invested_Capital']:>13.2f} {r['Current_Value']:>13.2f} "
            f"{r['Gain_Loss_USD']:>+10.2f} {r['Gain_Loss_Pct']:>+7.2f}%"
        )

    print("-" * 105)
    print(
        f"{'TOTAL':<8} {'':<22} {'':>8} {'':>9} {'':>9} "
        f"{total_invested:>13.2f} {total_current_value:>13.2f} "
        f"{total_gain_loss:>+10.2f} {total_pct_change:>+7.2f}%"
    )
    print("=" * 105)

    fieldnames = [
        "Timestamp",
        "Ticker",
        "Company",
        "Sector",
        "Shares",
        "Buy_Price",
        "Current_Price",
        "Invested_Capital",
        "Current_Value",
        "Gain_Loss_USD",
        "Gain_Loss_Pct",
    ]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(output_filename, mode="w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({"Timestamp": timestamp, **r})

        writer.writerow({
            "Timestamp": timestamp,
            "Ticker": "TOTAL",
            "Company": "All Holdings",
            "Sector": "-",
            "Shares": "",
            "Buy_Price": "",
            "Current_Price": "",
            "Invested_Capital": round(total_invested, 2),
            "Current_Value": round(total_current_value, 2),
            "Gain_Loss_USD": round(total_gain_loss, 2),
            "Gain_Loss_Pct": round(total_pct_change, 2),
        })

    print(f"\n[Success] Portfolio summary exported to '{output_filename}'.\n")


if __name__ == "__main__":
    sp500_data = load_sp500_metadata()
    user_portfolio = collect_portfolio_entries(sp500_data, REFERENCE_PRICES.copy())
    analyze_and_export(user_portfolio, "portfolio_summary.csv")