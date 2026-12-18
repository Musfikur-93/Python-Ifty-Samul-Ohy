import json
import logging
from pathlib import Path

DATA_DIR = Path("data")
DATA_FILE = DATA_DIR / "library.json"
LOG_FILE = DATA_DIR / "library.log"

# 5. logging setup (Python 3.9+)
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
)


# 1. Class Book
class Book:
    def __init__(self, title, author, copies):
        self.title = title
        self.author = author
        self.copies = copies


# 2. Class Member o StudentMember
class Member:
    limit = 3

    def __init__(self, name):
        self.name = name
        self.borrowed = []

    def fine(self, days):
        if days <= 14:
            return 0
        return (days - 14) * 5


class StudentMember(Member):
    limit = 2

    def fine(self, days):
        return super().fine(days) / 2


# 3. Custom Exception class-gulo
class LibraryError(Exception):
    pass


class BookNotAvailable(LibraryError):
    pass


class LimitExceeded(LibraryError):
    pass


class NotBorrowed(LibraryError):
    pass


def format_tk(amount):
    if amount == int(amount):
        return str(int(amount))
    return f"{amount:.2f}"


# 4. Class Library
class Library:
    def __init__(self, data_file=DATA_FILE):
        self.data_file = Path(data_file)
        self.books = {}
        self.members = {}
        self.total_fine = 0
        self.load()

    def _setup_default_data(self):
        self.books = {
            "Pother Panchali": Book("Pother Panchali", "Bibhutibhushan Bandyopadhyay", 2),
            "Himu": Book("Himu", "Humayun Ahmed", 1),
            "Feluda Somogro": Book("Feluda Somogro", "Satyajit Ray", 1),
        }
        self.members = {
            "Karim": Member("Karim"),
            "Nila": StudentMember("Nila"),
        }
        self.total_fine = 0

    def borrow(self, member, title):
        if title not in self.books or self.books[title].copies == 0:
            msg = f"{title} ekhon pathagare nei"
            logging.warning(f"BookNotAvailable: {msg}")
            raise BookNotAvailable(msg)

        if len(member.borrowed) >= member.limit:
            msg = f"{member.name} eksathe {member.limit}-tar beshi boi nite parbe na"
            logging.warning(f"LimitExceeded: {msg}")
            raise LimitExceeded(msg)

        self.books[title].copies -= 1
        member.borrowed.append(title)
        logging.info(f"Dhar: {member.name} -> {title} (Baki copy: {self.books[title].copies})")

    def return_book(self, member, title, days):
        if title not in member.borrowed:
            msg = f"{member.name} '{title}' boiti dhar neyni"
            logging.warning(f"NotBorrowed: {msg}")
            raise NotBorrowed(msg)

        member.borrowed.remove(title)
        self.books[title].copies += 1

        fine_amount = member.fine(days)
        self.total_fine += fine_amount
        logging.info(
            f"Ferot: {member.name} -> {title} ({days} din por, Jorimana: Tk {format_tk(fine_amount)})"
        )
        return fine_amount

    def save(self):
        books_data = []
        for book in self.books.values():
            books_data.append({
                "title": book.title,
                "author": book.author,
                "copies": book.copies,
            })

        members_data = []
        for member in self.members.values():
            member_type = "student" if isinstance(member, StudentMember) else "member"
            members_data.append({
                "name": member.name,
                "type": member_type,
                "borrowed": member.borrowed,
            })

        data = {
            "books": books_data,
            "members": members_data,
            "total_fine": self.total_fine,
        }

        with self.data_file.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self):
        try:
            with self.data_file.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            self._setup_default_data()
            self.save()
            return
        except json.JSONDecodeError:
            print("library.json noshto hoye geche, shurur data diye notun kore chalu hocche")
            self._setup_default_data()
            self.save()
            return

        self.books = {}
        for b in data.get("books", []):
            book = Book(b["title"], b["author"], b["copies"])
            self.books[book.title] = book

        self.members = {}
        for m in data.get("members", []):
            if m["type"] == "student":
                member = StudentMember(m["name"])
            else:
                member = Member(m["name"])
            member.borrowed = m.get("borrowed", [])
            self.members[member.name] = member

        self.total_fine = data.get("total_fine", 0)


def show_books(lib):
    print("\n" + "=" * 58)
    print("                     BOIYER OBOSTHA")
    print("=" * 58)
    for book in lib.books.values():
        print(f"{book.title:<16} | {book.author:<29} | Copy: {book.copies}")
    print("=" * 58)


def show_members(lib):
    print("\n" + "=" * 58)
    print("                   SODOSSODER OBOSTHA")
    print("=" * 58)
    for member in lib.members.values():
        role = "Chatro" if isinstance(member, StudentMember) else "Sadharon"
        books_text = ", ".join(member.borrowed) if member.borrowed else "Kono boi nei"
        print(
            f"{member.name} ({role}) | Dhar: {len(member.borrowed)}/{member.limit} | Boi: {books_text}"
        )
    print("-" * 58)
    print(f"Mot jorimana aday: Tk {format_tk(lib.total_fine)}")
    print("=" * 58)


# 6. Main Menu
def main():
    lib = Library()

    while True:
        print("\n=== PARAR PATHAGAR ===")
        print("1. Boi dhar")
        print("2. Boi ferot (koto din por)")
        print("3. Boiyer obostha")
        print("4. Sodossoder obostha")
        print("0. Ber howa")

        choice = input("Option likhun: ").strip()

        if choice == "1":
            name = input("Sodosser nam likhun: ").strip()
            if name not in lib.members:
                print("Ei name kono sodosso nei")
                continue

            title = input("Boiyer nam likhun: ").strip()
            try:
                lib.borrow(lib.members[name], title)
                lib.save()
                print(
                    f"Sofol: {name} nilo '{title}' (Baki copy: {lib.books[title].copies})"
                )
            except LibraryError as e:
                print(f"{type(e).__name__}: {e}")

        elif choice == "2":
            name = input("Sodosser nam likhun: ").strip()
            if name not in lib.members:
                print("Ei name kono sodosso nei")
                continue

            title = input("Boiyer nam likhun: ").strip()
            raw_days = input("Koto din por ferot dicchen?: ").strip()
            try:
                days = int(raw_days)
                if days < 0:
                    print("Diner songkha minus hote pare na")
                    continue

                fine = lib.return_book(lib.members[name], title, days)
                lib.save()
                print(
                    f"Sofol: {name} ferot dilo '{title}' | Jorimana: Tk {format_tk(fine)}"
                )
            except ValueError:
                print("Vul input! Diner ghore shudhu songkha likhun")
            except LibraryError as e:
                print(f"{type(e).__name__}: {e}")

        elif choice == "3":
            show_books(lib)

        elif choice == "4":
            show_members(lib)

        elif choice == "0":
            lib.save()
            print("Pathagar bondho kora holo. Dhonnobad!")
            break

        else:
            print("Sothik option din (0 theke 4)")


if __name__ == "__main__":
    main()
