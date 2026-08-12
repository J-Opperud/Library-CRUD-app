"""
Module 3 Project: Library Management System
cli.py — Command-line interface

Your job: Implement each menu handler function below.
The main menu loop is already provided — just fill in the handlers.
"""
from sqlalchemy.exc import IntegrityError
from library_system import (
    init_db,
    add_author,
    add_book,
    add_member,
    checkout_book,
    return_book,
    lookup_author,
    search_books_by_title,
    get_member_current_borrowings,
    get_overdue_books
    )
    


def menu_add_book():
    """Prompt for book details and add to the database."""
    
    title = input("Book title: ").strip()
    if not title:
        print("Error: Must be a valid title.")
        return

    
    isbn = input("ISBN: ").strip()
    if not isbn:
        print("Error: Must contain numbers only no dashes or spaces")
        return

    
    author_name = input("Author name: ").strip()
    if not author_name:
        print("Error: Musts contain letters ")
        return

    try:
        year_published = int(input("Year published: "))
    except ValueError:
        print("Error: Must be a vaild XXXX year.")
        return

    
    
    author_id = lookup_author(author_name)

    if author_id is None:
        bio = input("Author bio (optional): ").strip()
    try:
        author = add_author(author_name, bio or None)
        author_id = author.id
    except IntegrityError:
            print("Error: Author could not be added.")
            return

    try:
        book = add_book(
            title,
            isbn,
            author_id,
            year_published
        )

        print(f"Book added: {book.title} ID: {book.id}")

    except ValueError as error:# = e , going forward
        print(f"Error: {error}") # = e , going forward
            # called from the crud backend functions
    
def menu_add_member():
    """Prompt for member details and register the member."""

    name = input("Member name: ").strip()
    if not name:
        print("Error: vaild name is required.")
        return

    email = input("Member email: ").strip()
    if not email:
        print("Error: email cannot be blank.")
        return

    if "@" not in email or "." not in email:
        print("Error: Please enter a valid email address.")
        return

    try:
        member = add_member(name, email)

        print(f"Member added: {member.name} (ID: {member.id})")

    except IntegrityError:
        print("Error: A member with that email already exists.")

    except ValueError as e:
        print(f"Error: {e}")

def menu_search_books():
    """Displays user seach by title ."""
    title = input("Search title: ").strip()

    if not title:
        print("Error: Search term is required.")
        return


    books = search_books_by_title(title)

    if not books:
        print("No books found")
        return

    for book in books:
        print(f"Book ID: {book.id}")
        print( f"Title: {book.title}")
        print(f"ISBN: {book.isbn}")



def menu_checkout():
    """Prompt for book ID and borrower ID, then check out the book."""
    try:
       book_id = int(input("Book ID: "))
    except ValueError:
        print("Error: Book ID must be a number.")
        return


    try:
        member_id = int(input("Member ID: "))
    except ValueError:
        print("Error: Member ID must be a number.")
        return

    try:
        checkout = checkout_book(book_id, member_id)

        print(f"Book checked out successfully. "
            f"Checkout ID: {checkout.id}")

    except ValueError as e:
        print(f"Error: {e}")
  

def menu_return():
    """Prompt for checkout ID and return the book."""

    try:
        checkout_id = int(input("checkout ID: "))
    except ValueError:
        print("Error: Must be a vaild number id")
        return

    try:
        checkout = return_book(checkout_id)
        print(f"Book returned successfully. Checkout ID: {checkout.id}")

    except ValueError as e:
        print(f"Error: {e}")

   

def menu_member_borrowings():
    """Display a member's current borrowings."""

    
    member_input = input("Member ID: ").strip()
    if not member_input:
        print("Error: Checkout id must be a member id.")
        return

    if not member_input:
        print("Error: Member ID is required.")
        return

    try:
        member_id = int(member_input)
    except ValueError:
        print("Error: Member ID must be a number.")
        return

    borrowings = get_member_current_borrowings(member_id)

    if not borrowings:
        print("Member has no current borrowings.")
        return

    for checkout in borrowings:
        print(
            f"Checkout ID: {checkout.id} | "
            f"Book: {checkout.book.title}"
            )
   

def menu_overdue():
    """Display all overdue checkouts."""
   
    overdue_books = get_overdue_books()
    
    if not overdue_books:
        print("No overdue books.")
        return

    for checkout in overdue_books:
        print(
            f"Checkout ID: {checkout.id} | "
            f"Book: {checkout.book.title} | "
            f"Member: {checkout.member.name}"
            )


   





def main():
    init_db()

    try:
        while True:
            print("\n=== Library Management System ===")
            print("1. Add a book")
            print("2. Add a member")
            print("3. Search books")
            print("4. Checkout a book")
            print("5. Return a book")
            print("6. View member's borrowings")
            print("7. View overdue books")
            print("8. Exit")

            choice = input("\nChoose an option (1-8): ").strip()

            if choice == "1":
                menu_add_book()
            elif choice == "2":
                menu_add_member()
            elif choice == "3":
                menu_search_books()
            elif choice == "4":
                menu_checkout()
            elif choice == "5":
                menu_return()
            elif choice == "6":
                menu_member_borrowings()
            elif choice == "7":
                menu_overdue()
            elif choice == "8":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please enter 1-8.")
    except KeyboardInterrupt:
        print("\n\n Goodbye!")
    


if __name__ == "__main__":
    main()
