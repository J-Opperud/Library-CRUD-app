
from sqlalchemy import(
    create_engine,
    String,Integer, 
    ForeignKey, 
    Table, 
    Column, 
    Date, 
    select, 
    event, 
    CheckConstraint,
    func
    )

from sqlalchemy.orm import (
    DeclarativeBase, 
    Mapped, 
    mapped_column, 
    relationship, 
    Session, 
    selectinload
    )

from datetime import(date, timedelta)

engine = create_engine("sqlite:///library.db", echo=False)

@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    """Enable SQLite foreign-key enforcement for every connection."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

class Base(DeclarativeBase):
    pass

# Book <-> Author many-to-many association table
book_authors = Table(
    'book_authors',
    Base.metadata,

Column(
    "book_id",
    ForeignKey('books.id'),
    primary_key=True
    ),
Column(
    "author_id",
    ForeignKey("authors.id"),
    primary_key=True
    )
    )


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(
        primary_key=True
        )

    name: Mapped[str] = mapped_column(
        String,
        nullable=False
        )

    bio: Mapped[str | None] = mapped_column(
        String,
        nullable=True
        )

    books: Mapped[list["Book"]] = relationship(
        secondary=book_authors,
        back_populates="authors"
        )

# class Genre(Base):
#     __tablename__ = "genres"
#     pass


class Book(Base):
    __tablename__ = "books"

    __table_args__ = (
        CheckConstraint(
            "available_copies >= 0",
            name="check_available_copies_nonnegative"),
            )

    id: Mapped[int] = mapped_column(
        primary_key=True
        )
    title: Mapped[str] = mapped_column(
        String,
        nullable=False
        )
    isbn: Mapped[str] = mapped_column(
        String,
        unique=True,
        nullable=False
        )
    year_published: Mapped[int| None] = mapped_column(
        Integer,
        nullable=True
        )
    available_copies: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1
        )
    authors: Mapped[list["Author"]] = relationship(
        secondary=book_authors,
        back_populates="books"
        ) 
    checkouts: Mapped[list["Checkout"]] = relationship(
        back_populates="book"
    )



    
    
class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(
        primary_key=True
        )
    name: Mapped[str] = mapped_column(
        String,
        nullable=False
        )
    email: Mapped[str] = mapped_column(
        String,
        unique=True,
        nullable=False
        )
    membership_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        default=date.today
        )
    checkouts: Mapped[list["Checkout"]] = relationship(
        back_populates="member"
    )
    
    
class Checkout(Base):
    __tablename__ = "checkouts"
    id: Mapped[int] = mapped_column(
        primary_key=True
        )
    book_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("books.id"),
        )
    member_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("members.id"),
        )
    checkout_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        default=date.today
        )
    due_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
        )
    return_date: Mapped[date | None] = mapped_column(   
        Date,
        nullable=True
        ) 
    book: Mapped["Book"] =relationship(
        back_populates="checkouts"
        )
    member: Mapped["Member"] = relationship(
        back_populates="checkouts"
        )
    

def init_db():
    """"""
    Base.metadata.create_all(engine)
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
# ============================================================
# CRUD FUNCTIONS — implement each one
# ============================================================


def add_book(
    title: str,
    isbn: str,
    author_id: int,
    year_published: int = None
    ):
    """
    Add a new book using an existing author ID.
    Returns the created Book object.
    """
    with Session(engine) as session:
        author = session.get(Author, author_id)

        if author is None:
            raise ValueError("Author not found.")

        book = Book(
            title=title,
            isbn=isbn,
            year_published=year_published,
            authors=[author]
            )

        session.add(book)
        session.commit()
        session.refresh(book)

        return book
def add_author(name: str, bio: str = None):
    """Add a new author. Returns the created Author object."""
    with Session(engine) as session:
        author = Author(
            name=name,
            bio=bio
            )

    session.add(author)
    session.commit()
    session.refresh(author)

    return author




def add_member(name: str, email: str):
    """Register a new Member. Returns the created Member object."""
    with Session(engine) as session:
        member = Member(
            name=name,
            email=email,
            )

        session.add(member)
        session.commit()
        session.refresh(member)

    return member





def checkout_book(book_id: int, member_id: int, days: int = 14):
    """Check out a book to a member.
Returns the created Checkout object.
"""
    with Session(engine) as session:
        member = session.get(Member, member_id)
        book = session.get(Book, book_id)

        if member is None:
            raise ValueError("Member not found.")

        if book is None:
            raise ValueError("Book not found.")


        if book.available_copies <= 0:
            raise ValueError("Book is not available.")

        
        checkout = Checkout(
            book=book,
            member=member,
            checkout_date=date.today(),
            due_date=date.today() + timedelta(days=days)
            )


        book.available_copies -= 1


        session.add(checkout)
        session.commit()
        session.refresh(checkout)

        return checkout

def return_book(checkout_id: int):
    """
    Return a book. Sets book.available = True, sets return_date = today.
    Returns the updated Checkout object.
    """
    with Session(engine) as session:

        
       
        checkout = session.get(Checkout, checkout_id)
        
        if checkout.return_date is not None:
            raise ValueError("Book has already been returned.")

        checkout.return_date=date.today()
            

        checkout.book.available_copies += 1

        
        session.commit()

        session.refresh(checkout)
        
        return checkout
# ============================================================
# READ FUNCTIONS
# ============================================================
def get_all_books() -> list:
    """Return all Book objects where available == True."""
    with Session(engine) as session:
        books = session.scalars(select(Book)).all()
        return books
        
def search_books_by_title(title: str)-> list:
    """Return books whose titles contain the search term."""
    with Session(engine) as session:
        books = session.scalars(
            select(Book)
            .where(Book.title
            .ilike(f"%{title}%"))).all()
            
        return books 

def find_books_by_author(author_name: str) -> list:
    """Return all books whose author name contains author_name (case-insensitive)."""
    with Session(engine) as session:
        books = session.scalars(
        select(Book).join(Book.authors)
        .where(Author.name
        .ilike(f"%{author_name}%"))
        ).all()

    return books

def lookup_author(name: str):
    with Session(engine) as session:
        author = session.query(Author).filter(
            func.lower(func.trim(Author.name)) == name.strip().lower()
        ).first()

        if author:
            return author.id

        return None

def get_member_current_borrowings(member_id: int) -> list:
    """Returns Members current borrowings"""
    with Session(engine) as session:
        borrowings = session.scalars(
            select(Checkout)
            .options(selectinload(Checkout.book))
            .where(Checkout.member_id == member_id).
            where(Checkout.return_date.is_(None))
        ).all()

        return borrowings
# ============================================================
# UPDATE FUNCTIONS
# ============================================================


def get_overdue_books() -> list:
    """Return all Checkout objects where due_date < today and return_date is None."""

    with Session(engine) as session:
        overdue = session.scalars(
            select(Checkout)
            .options(
            selectinload(Checkout.book),
            selectinload(Checkout.member))
            .where(Checkout.due_date < date.today()).
            where(Checkout.return_date.is_(None))
        ).all()

        return overdue

def update_member_email(member_id: int, new_email: str):
    """Update a member's email and return the updated Member."""
    with Session(engine) as session:
        member = session.get(Member, member_id)

        member.email = new_email

        session.commit()
        session.refresh(member)

        return member
# ============================================================
# DELETE FUNCTIONS
# ============================================================

def delete_book(book_id: int):
     """Delete a book if it is not currently borrowed."""
     with Session(engine) as session:

         book = session.get(Book,book_id)

         active_checkouts = [
             checkout
             for checkout in book.checkouts
             if checkout.return_date is None
            ]

         if active_checkouts:
             raise ValueError( "Cannot delete a book that is currently borrowed.")


         session.delete(book)
         session.commit()


def delete_member(member_id: int):
    """Delete a member if they have no active borrowings."""

    with Session(engine) as session:
        member = session.get(Member, member_id)

        active_checkouts = [
            checkout
            for checkout in member.checkouts
            if checkout.return_date is None
            ]

        if active_checkouts:
            raise ValueError( "Cannot delete a member with active borrowings.")


        session.delete(member)
        session.commit()

    


         



    


    
    


