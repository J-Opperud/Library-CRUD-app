"""
seed_data.py — Populate the database with sample data for testing.

Run this AFTER creating database:
python seed_data.py
"""

from datetime import date, timedelta

from library_system import (
init_db,
add_author,
add_book,
add_member,
Checkout,
Session,
engine,
)

def seed():
    init_db()
    print("Database initialized.")

# ============================================================
# AUTHORS
# ============================================================

    brown = add_author(
        "Margaret Wise Brown",
        "American author best known for classic children's books."
    )

    milne = add_author(
        "A. A. Milne",
        "English author best known for the Winnie-the-Pooh stories."
    )

    tolkien = add_author(
        "J.R.R. Tolkien",
        "English writer and scholar best known for The Hobbit and The Lord of the Rings."
    )

    lewis = add_author(
        "C.S. Lewis",
        "British author and scholar best known for The Chronicles of Narnia."
    )

    keller = add_author(
        "Helen Keller",
        "American author, educator, and advocate."
    )

    miller = add_author(
        "Rex Miller",
        "Author of technical and trade-related books."
    )

    print("Authors added.")

# ============================================================
# BOOKS
# ============================================================

    books = []

    books.append(add_book(
        "Goodnight Moon",
        "9780000000001",
        brown.id,
        1947
        ))

    books.append(add_book(
        "The Runaway Bunny",
        "9780000000002",
        brown.id,
        1942
        ))

    books.append(add_book(
        "Winnie-the-Pooh",
        "9780000000003",
        milne.id,
        1926
        ))

    books.append(add_book(
        "The Hobbit",
        "9780000000004",
        tolkien.id,
        1937
            ))

    books.append(add_book(
        "The Fellowship of the Ring",
        "9780000000005",
        tolkien.id,
        1954
        ))

    books.append(add_book(
        "The Lion, the Witch and the Wardrobe",
        "9780000000006",
        lewis.id,
        1950
        ))

    books.append(add_book(
        "The Complete Guide to Home Repair",
        "9780000000007",
        miller.id,
        2004
        ))

    books.append(add_book(
        "Pumps & Hydraulics",
        "9780000000008",
        miller.id,
        2004
        ))

    books.append(add_book(
        "The Story of My Life",
        "9780000000009",
        keller.id,
        1903
        ))

    books.append(add_book(
        "The Visual Guide to Carpentry",
        "9780000000010",
        miller.id,
        2001
        ))

    print("10 books added.")

    # ============================================================
    # MEMBERS
    # ============================================================

    members = []

    members.append(add_member(
        "Melvil Dewey",
        "Dewey@example.com"
        ))

    members.append(add_member(
        "Charles Ammi Cutter",
        "cutter@example.com"
        ))

    members.append(add_member(
        "S. R. Ranganathan",
        "sr@example.com"
        ))

    members.append(add_member(
        "Anthony Panizzi",
        "anthony@example.com"
        ))

    members.append(add_member(
        "Shiyali Ranganathan",
        "shiyalih@example.com"
        ))

    print("5 members added.")

# ============================================================
# BORROWINGS
#
# We create these directly because checkout_book() always
# uses today's date. Direct creation lets us demonstrate
# returned, current, and overdue borrowings.
# ============================================================

    today = date.today()

    with Session(engine) as session:

        # --------------------------------------------------------
        # 1. Returned borrowing
        # --------------------------------------------------------

        checkout = Checkout(
            book_id=books[0].id,
            member_id=members[0].id,
            checkout_date=today - timedelta(days=30),
            due_date=today - timedelta(days=16),
            return_date=today - timedelta(days=20)
            )

        session.add(checkout)

        # --------------------------------------------------------
        # 2. Returned borrowing
        # --------------------------------------------------------

        checkout = Checkout(
            book_id=books[1].id,
            member_id=members[1].id,
            checkout_date=today - timedelta(days=25),
            due_date=today - timedelta(days=11),
            return_date=today - timedelta(days=14)
            )

        session.add(checkout)

        # --------------------------------------------------------
        # 3. Returned borrowing
        # --------------------------------------------------------

        checkout = Checkout(
            book_id=books[3].id,
            member_id=members[2].id,
            checkout_date=today - timedelta(days=40),
            due_date=today - timedelta(days=26),
            return_date=today - timedelta(days=30)
            )

        session.add(checkout)

        # --------------------------------------------------------
        # 4. Returned borrowing
        # --------------------------------------------------------

        checkout = Checkout(
            book_id=books[6].id,
            member_id=members[3].id,
            checkout_date=today - timedelta(days=20),
            due_date=today - timedelta(days=6),
            return_date=today - timedelta(days=8)
            )

        session.add(checkout)

        # --------------------------------------------------------
        # 5. Current borrowing
        # --------------------------------------------------------

        checkout = Checkout(
            book_id=books[4].id,
            member_id=members[0].id,
            checkout_date=today - timedelta(days=3),
            due_date=today + timedelta(days=11),
            return_date=None
            )


        books[4].available_copies -= 1
        session.add(checkout)

        # --------------------------------------------------------
        # 6. Current borrowing
        # --------------------------------------------------------

        checkout = Checkout(
            book_id=books[5].id,
            member_id=members[1].id,
            checkout_date=today - timedelta(days=5),
            due_date=today + timedelta(days=9),
            return_date=None
            )


        books[5].available_copies -= 1
        session.add(checkout)

        # --------------------------------------------------------
        # 7. OVERDUE borrowing
        # --------------------------------------------------------

        checkout = Checkout(
            book_id=books[7].id,
            member_id=members[2].id,
            checkout_date=today - timedelta(days=30),
            due_date=today - timedelta(days=16),
            return_date=None
            )

        books[7].available_copies -= 1
        session.add(checkout)

        # --------------------------------------------------------
        # 8. OVERDUE borrowing
        # --------------------------------------------------------

        checkout = Checkout(
            book_id=books[9].id,
            member_id=members[4].id,
            checkout_date=today - timedelta(days=25),
            due_date=today - timedelta(days=11),
            return_date=None
            )

        books[9].available_copies -= 1
        session.add(checkout)

        session.commit()

        print("8 borrowings added.")
        print()
        print("Seed complete!")
        print("10 books")
        print("6 authors")
        print("5 members")
        print("8 borrowings")
        print("4 returned")
        print("2 current")
        print("2 overdue")

if __name__ == "__main__":
   
    seed()