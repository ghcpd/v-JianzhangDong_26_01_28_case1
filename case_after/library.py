# Minimal Book class for validator testing
class Book:
    def __init__(self, title, author, year, ISBN=None, price=100):
        self.id = None
        self.isbn = ISBN
        self.title = title
        self.author = author
        self.year = year
        self.available = False
        self.count = 0
        self.price = price
