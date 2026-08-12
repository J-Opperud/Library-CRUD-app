# this test will drop all data currently in the database using Base.metadata.drop() do not run on active db

from sqlalchemy.orm import  Session

from sqlalchemy import inspect, text

from datetime import date, timedelta

from sqlalchemy.exc import IntegrityError



from library_system import (
    Base,
    engine,
    Author,
    Book,
    Member,
    Checkout,
    add_author,
    add_book,
    add_member,
    checkout_book,
    return_book,
    get_all_books,
   search_books_by_title,
   find_books_by_author,
   get_member_current_borrowings,
   get_overdue_books,
   update_member_email,
   delete_book,
   delete_member
   )



def test_database_tables():

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    expected = {
        "authors",
        "books",
        "members",
        "checkouts",
        "book_authors"
    }

    assert expected.issubset(set(tables))

    print("✓ All required tables exist")
    print(f"  Tables: {', '.join(tables)}")


def test_foreign_keys_enabled():
    with engine.connect() as connection:
        result = connection.execute(
            text("PRAGMA foreign_keys")
        ).scalar()

        assert result == 1

    print("✓ SQLite foreign-key enforcement is enabled")


def test_invalid_foreign_key_rejected():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    with Session(engine) as session:
        invalid_checkout = Checkout(
            book_id=99999,
            member_id=member.id,
            checkout_date=date.today(),
            due_date=date.today() + timedelta(days=14)
        )

        session.add(invalid_checkout)

        try:
            session.commit()
            assert False, "Expected foreign-key constraint to reject checkout"
        except Exception:
            session.rollback()

    print("✓ Invalid foreign key is rejected")



def test_author_book_relationship():
    
    author = Author(name="Test Author")

    book = Book(
        title="Test Book",
        isbn="TEST-0010",
        year_published=2026,
        available_copies=1,
        authors=[author]
    )

    with Session(engine) as session:
        session.add(book)
        session.commit()

        session.refresh(book)

        assert book.authors[0].name == "Test Author"
        assert author.books[0].title == "Test Book"

    print("✓ Author to Book relationship works")

        
def test_member_checkout_book_relationship():

    member = Member(
        name="Test Member",
        email="testmember@example.com"
    )

    book = Book(
        title="Checkout Test Book",
        isbn="TEST-0011",
        year_published=2026,
        available_copies=1
    )

    checkout = Checkout(
        book=book,
        member=member,
        checkout_date=date.today(),
        due_date=date.today() + timedelta(days=14)
    )

    with Session(engine) as session:
        session.add(checkout)
        session.commit()

        session.refresh(checkout)

        assert checkout.book.title == "Checkout Test Book"
        assert checkout.member.name == "Test Member"

        assert book.checkouts[0].member.name == "Test Member"
        assert member.checkouts[0].book.title == "Checkout Test Book"

    print("✓ Member ↔ Checkout ↔ Book relationships work")



def test_add_author():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author(
        "J.R.R. Tolkien",
        "Author of The Lord of the Rings"
    )

    assert author.id is not None
    assert author.name == "J.R.R. Tolkien"
    assert author.bio == "Author of The Lord of the Rings"

    print("✓ Add author works")

def test_add_book():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    author = add_author("J.R.R. Tolkien")

    book = add_book("The Hobbit",
        "978-0618260300",
        author.id,
        1937)
    assert author.id is not None
    assert book.title == "The Hobbit"
    assert book.isbn == "978-0618260300"
    assert book.year_published == 1937
    print("✓ Add book works")

def test_duplicate_isbn_rejected():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    try:
        add_book(
            "The Hobbit Duplicate",
            "978-0618260300",
            author.id,
            1937
        )
        assert False, "Expected duplicate ISBN to be rejected"
    except Exception:
        pass

    print("✓ Duplicate ISBN is rejected")

def test_add_member():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    assert member.id is not None
    assert member.name == "Alice Chen"
    assert member.email == "alice@example.com"
    assert member.membership_date == date.today()

    print("✓ Add member works")

def test_checkout_book():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    original_copies = book.available_copies

    checkout = checkout_book(
        book.id,
        member.id
    )

    with Session(engine) as session:
        saved_book = session.get(Book, book.id)
        saved_checkout = session.get(Checkout, checkout.id)

        assert saved_checkout is not None
        assert saved_checkout.book_id == book.id
        assert saved_checkout.member_id == member.id

        assert saved_checkout.checkout_date == date.today()
        assert saved_checkout.due_date == date.today() + timedelta(days=14)
        assert saved_checkout.return_date is None

        assert saved_book.available_copies == original_copies - 1

    print("✓ Checkout book works")


def test_return_book():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    checkout = checkout_book(
        book.id,
        member.id
    )

    returned_checkout = return_book(checkout.id)

    with Session(engine) as session:
        saved_checkout = session.get(Checkout, checkout.id)
        saved_book = session.get(Book, book.id)

        assert returned_checkout.id == checkout.id

        assert saved_checkout.return_date == date.today()

        assert saved_book.available_copies == 1

    print("✓ Return book works")


def test_get_all_books():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book_1 = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    book_2 = add_book(
        "The Lord of the Rings",
        "978-0618640157",
        author.id,
        1954
    )

    books = get_all_books()

    assert len(books) == 2

    assert books[0].title == "The Hobbit"
    assert books[0].isbn == "978-0618260300"

    assert books[1].title == "The Lord of the Rings"
    assert books[1].isbn == "978-0618640157"

    print("✓ Get all books works")

def test_negative_available_copies_rejected():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        book = Book(
            title="Invalid Book",
            isbn="INVALID-001",
            year_published=2026,
            available_copies=-1
        )

        session.add(book)

        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            print("✓ Negative available copies are rejected")
            return

        assert False, "Database allowed negative available_copies"

def test_search_books_by_title():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    add_book(
        "The Lord of the Rings",
        "978-0618640157",
        author.id,
        1954
    )

    books = search_books_by_title("hobbit")

    assert len(books) == 1
    assert books[0].title == "The Hobbit"
    assert books[0].isbn == "978-0618260300"

    print("✓ Search books by title works")


def test_find_books_by_author():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author(
        "J.R.R. Tolkien",
        "Author of The Lord of the Rings"
    )

    add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    add_book(
        "The Lord of the Rings",
        "978-0618640157",
        author.id,
        1954
    )

    books = find_books_by_author("tolkien")

    assert len(books) == 2

    titles = {book.title for book in books}

    assert "The Hobbit" in titles
    assert "The Lord of the Rings" in titles

    print("✓ Find books by author works")

def test_get_member_current_borrowings():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book_1 = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    book_2 = add_book(
        "The Lord of the Rings",
        "978-0618640157",
        author.id,
        1954
    )

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    checkout_book(book_1.id, member.id)
    checkout_book(book_2.id, member.id)

    borrowings = get_member_current_borrowings(member.id)

    assert len(borrowings) == 2

    titles = {borrowing.book.title for borrowing in borrowings}

    assert "The Hobbit" in titles
    assert "The Lord of the Rings" in titles

    print("✓ Get member current borrowings works")


def test_get_overdue_books():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    checkout = checkout_book(
        book.id,
        member.id
    )

    with Session(engine) as session:
        saved_checkout = session.get(Checkout, checkout.id)

        saved_checkout.due_date = date.today() - timedelta(days=1)

        session.commit()

    overdue = get_overdue_books()

    assert len(overdue) == 1
    assert overdue[0].id == checkout.id
    assert overdue[0].return_date is None
    assert overdue[0].due_date < date.today()

    print("✓ Get overdue books works")

def test_update_member_email():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    updated_member = update_member_email(
        member.id,
        "alice.new@example.com"
    )

    with Session(engine) as session:
        saved_member = session.get(Member, member.id)

        assert updated_member.email == "alice.new@example.com"
        assert saved_member.email == "alice.new@example.com"

    print("✓ Update member email works")

def test_duplicate_member_email_rejected():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    add_member(
        "Alice Chen",
        "alice@example.com"
    )

    try:
        add_member(
            "Bob Martinez",
            "alice@example.com"
        )
        assert False, "Expected duplicate email to be rejected"
    except Exception:
        pass

    print("✓ Duplicate member email is rejected")

def test_delete_book():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    delete_book(book.id)

    with Session(engine) as session:
        saved_book = session.get(Book, book.id)

        assert saved_book is None

    print("✓ Delete book works")


def test_delete_member():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    delete_member(member.id)

    with Session(engine) as session:
        saved_member = session.get(Member, member.id)

        assert saved_member is None

    print("✓ Delete member works")

def test_required_fields_rejected():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    # Book requires title and ISBN
    with Session(engine) as session:
        book = Book(
            title=None,
            isbn="NULL-001"
        )
        session.add(book)

        try:
            session.commit()
            assert False, "Database allowed a Book with no title"
        except IntegrityError:
            session.rollback()

    # Author requires name
    with Session(engine) as session:
        author = Author(name=None)
        session.add(author)

        try:
            session.commit()
            assert False, "Database allowed an Author with no name"
        except IntegrityError:
            session.rollback()

    # Member requires name and email
    with Session(engine) as session:
        member = Member(
            name="Alice Chen",
            email=None
        )
        session.add(member)

        try:
            session.commit()
            assert False, "Database allowed a Member with no email"
        except IntegrityError:
            session.rollback()

    print("✓ Required fields are enforced")

def test_checkout_unavailable_book():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    # Make the book unavailable.
    with Session(engine) as session:
        saved_book = session.get(Book, book.id)
        saved_book.available_copies = 0
        session.commit()

    try:
        checkout_book(book.id, member.id)
        assert False, "Expected unavailable book to raise ValueError"
    except ValueError:
        pass

    with Session(engine) as session:
        saved_book = session.get(Book, book.id)

        assert saved_book.available_copies == 0

    print("✓ Cannot check out unavailable book")

def test_return_book_twice():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    checkout = checkout_book(book.id, member.id)

    return_book(checkout.id)

    try:
        return_book(checkout.id)
        assert False, "Expected second return to be rejected"
    except ValueError:
        pass

    with Session(engine) as session:
        saved_book = session.get(Book, book.id)
        assert saved_book.available_copies == 1

    print("✓ Cannot return a book twice")

def test_checkout_invalid_book_id():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    try:
        checkout_book(9999, member.id)
        assert False, "Expected invalid book ID to be rejected"
    except ValueError:
        pass

    print("✓ Invalid book ID is rejected")


def test_checkout_invalid_member_id():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    try:
        checkout_book(book.id, 9999)
        assert False, "Expected invalid member ID to be rejected"
    except ValueError:
        pass

    print("✓ Invalid member ID is rejected")

def test_delete_borrowed_book_rejected():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    checkout_book(book.id, member.id)

    try:
        delete_book(book.id)
        assert False, "Expected borrowed book deletion to be rejected"
    except ValueError:
        pass

    print("✓ Cannot delete borrowed book")


def test_delete_member_with_active_borrowing_rejected():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    checkout_book(book.id, member.id)

    try:
        delete_member(member.id)
        assert False, "Expected member deletion to be rejected"
    except ValueError:
        pass

    print("✓ Cannot delete member with active borrowing")  

def test_returned_book_not_in_current_borrowings():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    author = add_author("J.R.R. Tolkien")

    book = add_book(
        "The Hobbit",
        "978-0618260300",
        author.id,
        1937
    )

    member = add_member(
        "Alice Chen",
        "alice@example.com"
    )

    checkout = checkout_book(
        book.id,
        member.id
    )

    borrowings = get_member_current_borrowings(member.id)

    assert len(borrowings) == 1

    return_book(checkout.id)

    borrowings = get_member_current_borrowings(member.id)

    assert len(borrowings) == 0

    print("✓ Returned books are removed from current borrowings")

def test_add_book_invalid_author_rejected():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    try:
        add_book(
            "Invalid Author Book",
            "INVALID-AUTHOR-001",
            9999,
            2026
        )
        assert False, "Expected invalid author ID to be rejected"
    except ValueError:
        pass

    print("✓ Invalid author ID is rejected")   

if __name__ == "__main__":
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    print("\n____TABLES/RELATIONSHIPS_____\n")
    test_database_tables()

    test_author_book_relationship()

    test_member_checkout_book_relationship()

    print("\n_____DATABASE INTEGRITY_____\n")

    test_invalid_foreign_key_rejected()

    test_foreign_keys_enabled()

    test_duplicate_isbn_rejected()

    test_duplicate_member_email_rejected()

    test_negative_available_copies_rejected()

    test_required_fields_rejected()

    print("\n____CREATE_____\n")

    test_add_author()

    test_add_book()

    test_add_member()

    test_checkout_book()

    print("\n_____READ______\n")

    test_get_all_books()

    test_get_member_current_borrowings()

    test_search_books_by_title()

    test_find_books_by_author()

    test_get_overdue_books()

    test_add_book_invalid_author_rejected()

    test_returned_book_not_in_current_borrowings()

    print("\n___UPDATE___\n")

    test_return_book()

    test_update_member_email()

    print("\n___DELETE___\n")

    test_delete_book()

    test_delete_member()
    

    print("\n____EDGE CASES____\n")

    test_checkout_unavailable_book()
    test_return_book_twice()

    test_checkout_invalid_book_id()

    test_checkout_invalid_member_id()

    test_delete_member_with_active_borrowing_rejected()

    test_delete_borrowed_book_rejected()

    


    






