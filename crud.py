from operator import index

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

books = [
    {"id": 1,
      "title": "1984",
        "author": "George Orwell",
          "year": 1948},
    {"id": 2,
      "title": "To Kill a Mockingbird",
        "author": "Harper Lee",
          "year": 1960},
    {"id": 3,
       "title": "The Great Gatsby", 
         "author": "F. Scott Fitzgerald", 
           "year": 1925}
]

app = FastAPI()

@app.get("/books")
def get_books():
    return books

@app.get("/books/{book_id}")
def get_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book
    raise HTTPException(
        status_code=404,
        detail=f"Book with ID {book_id} not found."
    )

class Book(BaseModel):
    id: int
    title: str
    author: str
    year: int

@app.post("/books")
def create_book(book: Book):
   # Check for duplicate ID
    if any(existing_book["id"] == book.id for existing_book in books):
        raise HTTPException(
            status_code=400,
            detail=f"Book with ID {book.id} already exists."
        )
    new_book = book.model_dump()
    books.append(new_book)
    return {"message": "Book added successfully", "book": book}

class BookUpdate(BaseModel):
    id: int
    title: str
    author: str
    year: int

@app.put("/books/{book_id}")
def update_book(book_id: int, book_update: BookUpdate):
    for book in books:
        if book["id"] == book_id:
            book["title"] = book_update.title
            book["author"] = book_update.author
            book["year"] = book_update.year
            return {"message": "Book updated successfully", "book": book}
    raise HTTPException(
        status_code=404,
        detail=f"Book with ID {book_id} not found."
    )

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            books.remove(book)
            return {"message": "Book deleted successfully", "book": book}
    raise HTTPException(
        status_code=404,
        detail=f"Book with ID {book_id} not found."
    )

