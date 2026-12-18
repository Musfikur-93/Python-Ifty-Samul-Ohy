import csv
import json
from datetime import datetime
from pathlib import Path

# pathlib diye folder o file-er path thik kora
DATA_DIR = Path("data")
DATA_FILE = DATA_DIR / "fees.json"
LOG_FILE = DATA_DIR / "payments.log"
CSV_FILE = DATA_DIR / "fee_report.csv"


def ensure_data_dir():
    # data folder na thakle nijei baniye nebe
    DATA_DIR.mkdir(parents=True, exist_ok=True)


# 1. JSON theke data load kora
def load_data():
    ensure_data_dir()
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print("File noshto, notun khata shuru hocche")
        return {}


# 2. JSON file-e data save kora
def save_data(data):
    ensure_data_dir()
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# 3. Payment-er log file-e ek line-e jog kora (append mode)
def log_payment(name, amount):
    ensure_data_dir()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    line = f"{timestamp} | {name} | {amount}\n"
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line)


# Menu 1: Chatro jog kora
def add_student(data):
    name = input("Chatrer nam likhun: ").strip()
    if not name:
        print("Nam khali rakha jabe na")
        return

    if name in data:
        print("Ei name ekjon chatro agei ache")
        return

    raw_fee = input("Mashik fee likhun: ").strip()
    try:
        try:
            fee = int(raw_fee)
        except ValueError:
            raise ValueError("Shudhu songkha likhun")

        if fee <= 0:
            raise ValueError("Mashik fee 0-er beshi hote hobe")
    except ValueError as e:
        print(e)
        return

    data[name] = {"fee": fee, "paid": 0}
    save_data(data)
    print(f"{name} jukto hoyeche (Mashik fee: Tk {fee})")


# Menu 2: Fee joma neya (try/except o raise ValueError soho)
def pay_fee(data):
    name = input("Chatrer nam likhun: ").strip()

    try:
        student = data[name]  # nam khatay na thakle KeyError uthbe
        due = student["fee"] - student["paid"]

        if due == 0:
            print(f"{name}-er kono baki nei")
            return

        raw_amount = input(f"Jomar poriman likhun (Baki Tk {due}): ").strip()
        try:
            amount = int(raw_amount)
        except ValueError:
            raise ValueError("Shudhu songkha likhun")

        if amount <= 0:
            raise ValueError("Takar poriman 0-er beshi hote hobe")

        if amount > due:
            raise ValueError(f"Bakir cheye beshi! {name}-er sorbochcho baki Tk {due}")

        student["paid"] += amount
        save_data(data)
        log_payment(name, amount)
        new_due = student["fee"] - student["paid"]
        print(f"{name}-er Tk {amount} joma hoyeche. Baki: Tk {new_due}")

    except KeyError:
        print("Ei name kono chatro nei")
    except ValueError as e:
        print(e)


# Menu 3: Report dekha
def show_report(data):
    if not data:
        print("Khatay kono chatrer tottho nei")
        return

    total_paid = 0
    total_due = 0

    print("\n" + "=" * 48)
    print("             COACHING-ER FEE REPORT")
    print("=" * 48)
    print(f"{'Nam':<12} {'Mashik Fee':<12} {'Joma':<12} {'Baki'}")
    print("-" * 48)

    for name, info in data.items():
        fee = info["fee"]
        paid = info["paid"]
        due = fee - paid
        total_paid += paid
        total_due += due
        print(f"{name:<12} Tk {fee:<9} Tk {paid:<9} Tk {due}")

    print("-" * 48)
    print(f"Mot Joma: Tk {total_paid} | Mot Baki: Tk {total_due}")
    print("=" * 48)


# Menu 4: Excel-bandhob CSV report toiri
def export_csv(data):
    if not data:
        print("Report bananor moto kono data nei")
        return

    ensure_data_dir()
    with CSV_FILE.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Nam", "Mashik Fee", "Joma", "Baki"])
        for name, info in data.items():
            fee = info["fee"]
            paid = info["paid"]
            due = fee - paid
            writer.writerow([name, fee, paid, due])

    print(f"CSV report toiri hoyeche: {CSV_FILE}")


def main():
    data = load_data()

    while True:
        print("\n=== COACHING-ER FEE KHATA ===")
        print("1. Chatro jog (Nam ar mashik fee)")
        print("2. Fee joma")
        print("3. Report dekha")
        print("4. CSV report banano")
        print("0. Ber howa")

        choice = input("Option likhun: ").strip()

        if choice == "1":
            add_student(data)
        elif choice == "2":
            pay_fee(data)
        elif choice == "3":
            show_report(data)
        elif choice == "4":
            export_csv(data)
        elif choice == "0":
            print("Khata bondho kora holo. Dhonnobad!")
            break
        else:
            print("Sothik option din (0 theke 4)")


if __name__ == "__main__":
    main()
