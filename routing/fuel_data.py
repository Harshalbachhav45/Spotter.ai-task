import csv
import os

CSV_FILENAME = "fuel-prices-for-be-assessment.csv"

def get_average_price():
    """
    Reads routing/data/fuel-prices-for-be-assessment.csv
    and returns the average fuel price from that file.
    """
    base_dir = os.path.dirname(__file__)
    csv_path = os.path.join(base_dir, "data", CSV_FILENAME)

    # If file missing → default price
    if not os.path.exists(csv_path):
        return 3.5

    prices = []

    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)

        # find field containing word 'price'
        price_column = None
        for col in reader.fieldnames:
            if "price" in col.lower():
                price_column = col
                break

        if price_column is None:
            return 3.5

        for row in reader:
            try:
                val = float(row[price_column])
                prices.append(val)
            except:
                pass

    return sum(prices) / len(prices) if prices else 3.5
