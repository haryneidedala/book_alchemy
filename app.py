from flask import Flask, render_template, request, redirect, url_for, flash
import os
from data_models import db, Author, Book

app = Flask(__name__)
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'data/library.sqlite')}"
app.config['SECRET_KEY'] = 'your_secret_key_here'
db.init_app(app)

# Create data directory if not exists
if not os.path.exists(os.path.join(basedir, 'data')):
    os.makedirs(os.path.join(basedir, 'data'))

# Create tables
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    sort_by = request.args.get('sort', 'title')
    search_query = request.args.get('search', '')

    query = Book.query
    if search_query:
        query = query.filter(Book.title.ilike(f'%{search_query}%'))
    
    if sort_by == 'author':
        books = query.join(Author).order_by(Author.name).all()
    else:
        books = query.order_by(Book.title).all()
    
    return render_template('home.html', books=books, sort_by=sort_by, search_query=search_query)

@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    if request.method == 'POST':
        name = request.form['name']
        birth_date = request.form['birth_date'] or None
        date_of_death = request.form['date_of_death'] or None
        
        author = Author(name=name, birth_date=birth_date, date_of_death=date_of_death)
        db.session.add(author)
        db.session.commit()
        flash('Author added successfully!', 'success')
        return redirect(url_for('add_author'))
    
    return render_template('add_author.html')

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    authors = Author.query.all()
    
    if request.method == 'POST':
        title = request.form['title']
        isbn = request.form['isbn']
        publication_year = request.form['publication_year']
        author_id = request.form['author_id']
        
        book = Book(
            title=title,
            isbn=isbn,
            publication_year=publication_year,
            author_id=author_id
        )
        db.session.add(book)
        db.session.commit()
        flash('Book added successfully!', 'success')
        return redirect(url_for('add_book'))
    
    return render_template('add_book.html', authors=authors)

@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    author = book.author
    
    db.session.delete(book)
    
    # Delete author if they have no other books
    if author and not author.books:
        db.session.delete(author)
    
    db.session.commit()
    flash('Book deleted successfully!', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)