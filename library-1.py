# %%
from dataclasses import dataclass, field, replace
from enum import Enum
from collections import defaultdict
from collections.abc import Iterable
from my_ask import logger as log

# %%
@dataclass(frozen=True)
class Book:
    title: str
    author: str = "Unknown"
    _is_borrowed: bool = field(default=False, repr=False)

    @property
    def is_borrowed(self) -> bool:
        return self._is_borrowed
    
    @property
    def status(self) -> str:
        return "Borrowed" if self._is_borrowed else "Available"

# %%
class Outcome(Enum):
    # var = (title, is_warning)
    ADDED = ("📚 Added to catalog", False)
    DUPLICATE = ("♻️ Already exists, skipped duplicates", True)
    INVALID_TYPE = ("🚫 Invalid type, skipped these items", True)
    BORROWED = ("✅ Successfully borrowed", False)
    RETURNED = ("☑️ Successfully returned", False)
    ALREADY_BORROWED = ("🚫 Already borrowed, cannot borrow again", True)
    NOT_BORROWED = ("🚫 No currently borrowed, cannot return", True)
    NOT_FOUND = ("❓ Not found in catalog", True)

    def __init__(self, title: str, is_warning: bool) -> None:
        self.title = title
        self.is_warning = is_warning

# %%
class Report:
    def __init__(self):
        self._log: dict[Outcome, list[str]] = defaultdict(list)

    def add(self, outcome: Outcome, item: str) -> None:
        self._log[outcome].append(item)

    def __bool__(self) -> bool:
        return any(self._log.values())
    
    def __iter__(self) -> Iterable:
        return iter(self._log.items())

# %%
class LibraryNotifier:
    @staticmethod
    def announce(title_section: str, report: Report) -> Report:
        if not report:
            print("\n[ === Report === ]")
            print("Nothing to report")
            return report
        
        print(f"\n=== [ {title_section} ] ===")
        for outcome, items in report:
            message: str = f"[{outcome.title}]: {', '.join(items)}"
            (log.warning if outcome.is_warning else log.info)(message)

        return report
    
    @staticmethod
    def show_catalog(books: Iterable[Book]) -> None:
        if not books:
            print("\n=== [ Nothing in catalog to show ] ===")
            return

        print("\n=== [ Catalog ] ===")
        for book in books:
            log.info(f"[ {book.status} ]\n{book.title} — {book.author}")

# %%
class Library:
    def __init__(self):
        self.all_books: dict[str, Book] = {}

    def add_books(self, *items) -> Report:
        report = Report()

        for item in items:
            if isinstance(item, list):
                for sub in item:
                    self._add_single(sub, report)
            else:
                self._add_single(item, report)
        return report

    def _add_single(self, item, report: Report) -> None:
        book = self._to_book(item)
        
        if book is None:
            report.add(Outcome.INVALID_TYPE, str(item))
        elif book.title in self.all_books:
            report.add(Outcome.DUPLICATE, book.title)
        else:
            self.all_books[book.title] = book
            report.add(Outcome.ADDED, book.title)
    
    @staticmethod
    def _to_book(item) -> Book:
        match item:
            case Book(): # Book()
                return item
            case (str() as title): # "title"
                return Book(title=title)
            case (str() as title,): # ("title",)
                return Book(title=title)
            case (str() as title, str() as author): # ("title", "author")
                return Book(title=title, author=author)
            case _:
                return None # invalid type
        
    def borrow_books(self, *titles) -> Report:
            return self._transact(self._flatten(titles), to_borrowed=True)
    
    def return_books(self, *titles) -> Report:
        return self._transact(self._flatten(titles), to_borrowed=False)
    
    @staticmethod
    def _flatten(items) -> list[str]:
        flat: list[str] = []
        for item in items:
            if isinstance(item, (list, tuple)):
                flat.extend(item)
            else:
                flat.append(item)
        return flat
    
    def _transact(self, titles: list[str], to_borrowed: bool) -> Report:
        report = Report()
        
        for title in titles:
            book = self.all_books.get(title)
            if book is None:
                report.add(Outcome.NOT_FOUND, title)
            elif book.is_borrowed == to_borrowed:
                report.add(Outcome.ALREADY_BORROWED if book.is_borrowed else Outcome.NOT_BORROWED, title)
            else:
                # book.is_borrowed = to_borrowed \,/
                update_book = replace(book, _is_borrowed=to_borrowed)
                self.all_books[title] = update_book
                report.add(Outcome.BORROWED if to_borrowed else Outcome.RETURNED, title)
        return report

# %%
if __name__ == "__main__":
    test_lib = Library()

    print("\n⚡ [ CASE 1: Empty States Handling ]")
    LibraryNotifier.show_catalog(test_lib.all_books.values())

    LibraryNotifier.announce("Empty Add Request", test_lib.add_books())
    LibraryNotifier.announce("Empty Borrow Request", test_lib.borrow_books())

    print("\n⚡ [ CASE 2: Advanced Book Adding & Pattern Matching ]")
    LibraryNotifier.announce("Advanced Matching Add", test_lib.add_books(
        ("Foundation",), 

        [
            "The Hobbit", 
            ("The Silmarillion", "J.R.R. Tolkien")
        ],

        ("Too", "Many", "Elements"),
        {"title": "Snow Crash", "author": "Neal Stephenson"},
        ("Invalid Types", 999)
    ))

    print("\n⚡ [ CASE 3: Collection Flattening for Transaction ]")
    LibraryNotifier.announce("Borrow with Tuple Input", test_lib.borrow_books(("Foundation", "The Hobbit")))

    print("\n⚡ [ CASE 4: Logical Lifecycle & State Conflict ]")
    LibraryNotifier.announce("Return Available Book", test_lib.return_books("The Silmarillion"))
    LibraryNotifier.announce("Return Borrowed Book", test_lib.return_books("Foundation"))
    LibraryNotifier.announce("Double Return Check", test_lib.return_books("Foundation"))


    # Display all books
    print("\n⚡ [ CASE 5: Final Catalog Verification ]")
    LibraryNotifier.show_catalog(test_lib.all_books.values())
