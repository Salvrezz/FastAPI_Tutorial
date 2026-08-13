from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import get_db, engine
import model
from pydantic import BaseModel


app = FastAPI()

class Bookstore(BaseModel):
    id: int
    title: str
    author: str
    year: int

@app.post("/books/")
def create_book(book: Bookstore, db: Session = Depends(get_db)):
    new_book = model.Book(id=book.id, title=book.title, author=book.author, year=book.year)
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book


@app.get("/books")
def get_book(db: Session = Depends(get_db)):
    books = db.query(model.Book).all()
    return books