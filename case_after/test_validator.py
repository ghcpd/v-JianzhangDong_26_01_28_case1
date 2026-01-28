import unittest
from validator import Validator, Required, Email, Length, Phone, Isbn
from library import Book


class TestValidator(unittest.TestCase):
    def setUp(self):
        self.validator = Validator()
        self.validator.add_rule({
            "ISBN": {
                "type": str,
                "regexp": r"^(?:ISBN(?:-13)?:? )?(?=[0-9]{13}$|(?=(?:[0-9]+[- ]){4})[- 0-9]{17}$)97[89][- ]?[0-9]{1,5}[- ]?(?:[0-9]+[- ]?){2}[0-9X]$"
            },
        })
        self.validator.add_rule({
            "year": {
                "type": int,
                "min": 1900,
                "max": 2050
            },
        })

    def test_validate(self):
        book1 = Book("Python Crash Course", "Eric Matthes" ,2019, "9781718502703")
        book2 = Book("Python Hard Way", "Zed Shaw", 1899, "9780134692883")
        self.assertEqual(True, self.validator.validate(book1))
        self.assertAlmostEqual(False, self.validator.validate(book2))

    def test_validate_email_success(self):
        validator = Validator()
        validator.add({'email': [Required(), Email()]})
        data = {
            "email": "test@test.com"
        }
        result = validator.validate(data)
        self.assertEqual(True, result)
        self.assertEqual(0, len(validator.errors))

        data = {
            "email": "test@triangle.software"
        }
        result = validator.validate(data)
        self.assertEqual(True, result)

    def test_validate_complex_data(self):
        validator = Validator()
        validator.add({'name': [Required(), Length(min=3, max=50, message="Wrong Length")]})
        validator.add({'email': [Required(), Email()]})
        validator.add({'admin_email': [Email()]})
        data = {
            "name": "Test",
            "email": "test@triangle.software",
            "admin_email": "admin@triangle.software"
        }
        result = validator.validate(data)
        self.assertEqual(True, result)
        self.assertEqual(0, len(validator.errors))

    def test_validate_data_empty(self):
        validator = Validator()
        validator.add({'email': [Required(message="Field is required"), Email(message="Enter a valid email")]})
        data = {}
        result = validator.validate(data)
        self.assertEqual(False, result)
        self.assertEqual(2, len(validator.errors.get('email')))
        self.assertEqual('Field is required', validator.errors.get('email').pop(0))
        self.assertEqual('Enter a valid email', validator.errors.get('email').pop(0))

    def test_validate_email_invalid(self):
        validator = Validator()
        validator.add({'email': [Required(message="Field is required"), Email(message="Enter a valid email")]})
        data = {
            "email": "no_email"
        }
        result = validator.validate(data)
        self.assertEqual(False,result)
        self.assertEqual(1, len(validator.errors.get('email')))
        self.assertEqual('Enter a valid email', validator.errors.get('email').pop(0))

    def test_validate_phone_isbn(self):
        validator = Validator()
        validator.add({"phone" : [Phone(message="Wrong Phone"), Required(message="Field is required")]})
        validator.add({"isbn" : [Isbn(message="Wrong Isbn")]})
        data = {
            "phone" : "+1 (123) 456-7890",
            "isbn" : "9781718502703"
        }
        result = validator.validate(data)
        self.assertEqual(True, result)
        new_data ={
            "phone" : "12345"
        }
        self.assertEqual(validator.validate(new_data), False)
        self.assertEqual(1, len(validator.errors.get('phone')))

    def test_validate_book_empty_rules(self):
        """Test validate_book with empty rules"""
        validator = Validator()
        book = Book("Python Crash Course", "Eric Matthes", 2019, "9781718502703")
        result = validator.validate_book(book)
        self.assertEqual(True, result)

    def test_required_false_return(self):
        """Test Required validator returning False"""
        validator = Validator()
        validator.add({'name': [Required(message="Name is required")]})
        # Test with None
        data = {"name": None}
        result = validator.validate(data)
        self.assertEqual(False, result)
        self.assertEqual(1, len(validator.errors.get('name')))
        self.assertEqual('Name is required', validator.errors.get('name')[0])
        
        # Test with empty string
        validator = Validator()
        validator.add({'name': [Required(message="Name is required")]})
        data = {"name": ""}
        result = validator.validate(data)
        self.assertEqual(False, result)
        self.assertEqual(1, len(validator.errors.get('name')))

    def test_length_false_return(self):
        """Test Length validator returning False"""
        validator = Validator()
        validator.add({'name': [Length(min=3, max=10, message="Length must be between 3 and 10")]})
        # Test with string too short
        data = {"name": "ab"}
        result = validator.validate(data)
        self.assertEqual(False, result)
        self.assertEqual(1, len(validator.errors.get('name')))
        self.assertEqual('Length must be between 3 and 10', validator.errors.get('name')[0])
        
        # Test with string too long
        validator = Validator()
        validator.add({'name': [Length(min=3, max=10, message="Length must be between 3 and 10")]})
        data = {"name": "this is way too long"}
        result = validator.validate(data)
        self.assertEqual(False, result)
        self.assertEqual(1, len(validator.errors.get('name')))

    def test_isbn_false_return(self):
        """Test Isbn validator returning False"""
        validator = Validator()
        validator.add({'isbn': [Isbn(message="Invalid ISBN")]})
        # Test with invalid ISBN
        data = {"isbn": "invalid_isbn"}
        result = validator.validate(data)
        self.assertEqual(False, result)
        self.assertEqual(1, len(validator.errors.get('isbn')))
        self.assertEqual('Invalid ISBN', validator.errors.get('isbn')[0])
        
        # Test with another invalid ISBN
        validator = Validator()
        validator.add({'isbn': [Isbn(message="Invalid ISBN")]})
        data = {"isbn": "123"}
        result = validator.validate(data)
        self.assertEqual(False, result)
        self.assertEqual(1, len(validator.errors.get('isbn')))


if __name__ == "__main__":
    unittest.main()
