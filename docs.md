

## Overview

This project is a SQLAlchemy 2.0 library management system using a SQLite database. It manages authors, books, members, and checkouts through a command-line interface. The system supports CRUD operations, searching, borrowing and returning books, and tracking overdue items. Database relationships, constraints, validation, testing, and seed data were added to make the application reliable and demonstrate the required functionality.


## Development approach:

Build one function at a time.
Test the happy path.
Confirm the function works.
Continue through the required features.
Add edge cases after the main functionality is working.
Complete the CLI and seeding.
Run integration testing.
Structure

The project is being developed around these responsibilities:

models.py
    Database engine
    SQLAlchemy models
    Relationships

crud.py
    Create, Read, Update, Delete operations
    Database queries

test_lab.py
    Tests database structure
    Tests relationships
    Tests CRUD functions

seed.py
    Sample database data
    To be completed after CRUD functionality

main.py
    Command-line interface
    To be completed after CRUD functionality

## relationships


Relationship Tables

Books and authors use a many-to-many association table.




A book can have multiple authors, and an author can have multiple books.

Books and members are connected through Checkout:

Book.checkouts  <──────>  Checkout.book

Member.checkouts <──────> Checkout.member

Checkout is its own model because the relationship contains additional information:

checkout date
due date
return date

This allows the system to track the borrowing history rather than simply storing a relationship between books and members.

## SQLAlchemy Session Pattern

Database operations use a session:


with Session(engine) as session:
    author = Author(...)
    session.add(author)
    session.commit()
    session.refresh(author)

return author
Author(...)

Creates the Python/SQLAlchemy object.

author = Author(...)

At this point, the object exists in Python but has not been saved to the database.

session.add(author)

Stages the object to be inserted into the database.

session.commit()

Saves the pending change to the database.

session.refresh(author)

Refreshes the object from the database.

This is useful for database-generated values such as the new author's id.


## SQLAlchemy Query Pattern

A common SQLAlchemy 2.0 query pattern is:

session.scalars(
    select(Book)
).all()

The concepts can be remembered as:

select()         = What do I want?

session.scalars() = Give me the objects.

.all()            = Give me all matching objects.
Get All Books

The get_all_books() function retrieves all Book objects.

books = session.scalars(
    select(Book)
).all()

The CRUD function returns the books rather than printing them.

This keeps database operations separate from CLI presentation.

CRUD → returns data
CLI  → displays data
Search Books by Title

## Searching books by title.

The query uses ilike() for case-insensitive partial matching:

select(Book).where(
    Book.title.ilike(f"%{title}%")
)

The query can be understood as:

select(Book)
      ↓
look at Book.title
      ↓
where title matches the search
      ↓
ilike = case-insensitive matching
      ↓
% = allow characters before and after the search term



Books and authors have a many-to-many relationship, so the query needs to navigate that relationship.

select(Book)
    .join(Book.authors)
    .where(
        Author.name.ilike(f"%{author_name}%")
    )

The query follows:

Book
  ↓
Book.authors
  ↓
Author
  ↓
Author.name

This allows a partial, case-insensitive author search.


This demonstrates querying through a SQLAlchemy relationship rather than treating the tables as completely separate.

## Checkout a Book

checkout_book() creates a Checkout record and decreases the book's available copies.

The checkout records:

book
member
checkout_date
due_date
return_date

The due date is calculated from the checkout date:

date.today() + timedelta(days=days)

The checkout relationship connects the book and member:

checkout = Checkout(
    book=book,
    member=member,
    checkout_date=date.today(),
    due_date=date.today() + timedelta(days=days)
)

The book's available copies are then reduced:

book.available_copies -= 1


return_book() updates the existing checkout instead of creating a separate return record.

The checkout receives:

return_date = date.today()

The book's available copies increase:

book.available_copies += 1

This preserves the borrowing history in the checkouts table.


## Listing a member's current borrowings.

A current borrowing is a checkout where:

member_id matches
AND
return_date IS NULL

The query is:

select(Checkout)
    .where(Checkout.member_id == member_id)
    .where(Checkout.return_date.is_(None))

SQLAlchemy's:

.is_(None)

represents the SQL IS NULL comparison.

The function returns active Checkout objects.

Loading Related Books

The initial current-borrowings query exposed an important SQLAlchemy session issue.

A Checkout has a relationship to Book:

checkout.book

SQLAlchemy can normally load this relationship lazily. However, if the session closes before the relationship is accessed, the object can become detached from its session.

This caused:

DetachedInstanceError

The solution was to explicitly load the related books while the session is still open:

.options(selectinload(Checkout.book))

The query becomes:

borrowings = session.scalars(
    select(Checkout)
    .options(selectinload(Checkout.book))
    .where(Checkout.member_id == member_id)
    .where(Checkout.return_date.is_(None))
).all()

This allows returned Checkout objects to still provide access to:

borrowing.book.title

after the session has closed.

This is an example of SQLAlchemy relationship loading and session management working together.

testing stratergies
We deliberately created a known condition rather than depending on real-world dates.


## Command line interface 

The CLI provides a simple menu-driven interface for interacting with the library database.

It handles:

Adding books and authors
Adding members
Searching for books
Checking books out
Returning books
Viewing a member's current borrowings
Viewing overdue books
Exiting the application

The CLI is responsible for user input, validation, error handling, and displaying results. The actual database operations are handled by the CRUD functions in library_system.py.

                 Add Book
                    ↓
              Enter author
                    ↓
             Look up author
                    ↓
          ┌─────────┴─────────┐
          ↓                   ↓
       Found               Not found
          ↓                   ↓
   use existing ID       ask for bio
          ↓                   ↓
          │              create author
          │                   ↓
          │              get new ID
          └─────────┬─────────┘
                    ↓
                 Add book

This separation keeps the interface simple while keeping database logic out of the CLI.