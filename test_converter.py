import unittest
from converter import Converter


class TestConverter(unittest.TestCase):
    def test_upper_range(self):
        self.assertEqual(Converter.do(100.7), 1000)  
        self.assertEqual(Converter.do(150.0), 1000)

    
    def test_positive_range(self):
        self.assertEqual(Converter.do(100.6), 100)   
        self.assertEqual(Converter.do(65.7), 65)
        self.assertEqual(Converter.do(0.1), 0)       

   
    def test_zero_raises_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)

    
    def test_negative_range(self):
        self.assertEqual(Converter.do(-0.1), -5)     
        self.assertEqual(Converter.do(-10.5), -15)   
        self.assertEqual(Converter.do(-30.4), -35)   

    
    def test_lowest_range(self):
        self.assertEqual(Converter.do(-30.5), -2000)
        self.assertEqual(Converter.do(-94.5), -2000)


if __name__ == "__main__":
    unittest.main()

#python3 -m unittest test_converter.py -v