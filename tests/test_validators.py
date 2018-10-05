"""basic tests for type inference"""

import sys
sys.path.insert(0, '..')

from validators import infer_types, _is_numeric, _is_date


def test_numeric_detection():
    assert infer_types(['1', '2', '3', '4', '5']) == 'integer'
    assert infer_types(['1.5', '2.3', '4.0']) == 'float'
    assert infer_types(['1,000', '2,500', '3,100']) == 'float'


def test_date_detection():
    assert infer_types(['2018-01-01', '2018-02-15', '2018-03-20']) == 'date'
    assert infer_types(['01/15/2018', '02/20/2018']) == 'date'


def test_boolean_detection():
    assert infer_types(['true', 'false', 'true']) == 'boolean'
    assert infer_types(['yes', 'no', 'yes', 'no']) == 'boolean'


def test_string_fallback():
    assert infer_types(['hello', 'world', 'foo']) == 'string'


def test_email_detection():
    assert infer_types(['a@b.com', 'c@d.org']) == 'email'


def test_is_numeric():
    assert _is_numeric('123')
    assert _is_numeric('1,234')
    assert _is_numeric('12.5')
    assert not _is_numeric('abc')


def test_is_date():
    assert _is_date('2018-01-01')
    assert _is_date('01/15/2018')
    assert not _is_date('not a date')


if __name__ == '__main__':
    test_numeric_detection()
    test_date_detection()
    test_boolean_detection()
    test_string_fallback()
    test_email_detection()
    test_is_numeric()
    test_is_date()
    print('all tests passed')
