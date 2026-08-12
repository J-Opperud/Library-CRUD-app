# Library Management System

A command-line library management system built with **Python, SQLAlchemy 2.0, and SQLite**.

The application manages books, authors, members, and checkout history through a simple CLI. It includes database relationships, validation, error handling, automated tests, and sample seed data.

## Features

- Add books and authors
- Add library members
- Search books by title
- Search books by author
- Check books out
- Return books
- View a member's current borrowings
- View overdue books
- Track checkout and return dates
- Prevent duplicate ISBNs and member emails
- Enforce foreign-key relationships
- Prevent negative available copies
- Handle invalid user input gracefully
- Seed the database with sample data

## Technology

- **Python 3**
- **SQLAlchemy 2.0**
- **SQLite**
- Command-line interface

## Project Structure

```text
library-system/
│
├── library_system.py   # Models, database setup, and CRUD operations
├── cli.py              # Command-line interface
├── test_lab.py         # Database and functionality tests
├── seed_data.py        # Sample database data
├── library.db          # SQLite database
└── README.md