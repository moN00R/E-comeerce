import re
import datetime
from django.core.exceptions import ValidationError


def validation_decorator(type_name):
    def return_decorator(method):
        def decorated_method(value):
            try:
                method(value)
            except ValueError:
                raise ValidationError(f'{value} is not a valid {type_name} value.')
        return decorated_method
    return return_decorator


def range_validate(method, min, max):
    method(min)
    method(max)
    if min > max:
        raise ValidationError(f'{min} is bigger than {max} while in range.')


@validation_decorator('boolean')
def validate_bool(value):
    if value not in ['true', 'false']:
        raise ValueError()


@validation_decorator('integer')
def validate_int(value):
    int(value)


@validation_decorator('float')
def validate_float(value):
    float(value)


@validation_decorator('string')
def validate_str(value):
    str(value)


@validation_decorator('date')
def validate_date(value):
    datetime.datetime.strptime(value, '%Y-%m-%d').date()


@validation_decorator('time')
def validate_time(value):
    datetime.datetime.strptime(value, '%H:%M:%S').time()


@validation_decorator('datetime')
def validate_datetime(value):
    datetime.datetime.strptime(value, '%Y-%m-%d %H:%M:%S')


@validation_decorator('color')
def validate_color(value):
    pattern = re.compile(r'^#[a-fA-F0-9]{6}$')
    if not pattern.match(value):
        raise ValueError()


def validate_int_range(min, max):
    range_validate(validate_int, min, max)


def validate_float_range(min, max):
    range_validate(validate_float, min, max)


def validate_date_range(min, max):
    range_validate(validate_date, min, max)


def validate_time_range(min, max):
    range_validate(validate_time, min, max)


def validate_datetime_range(min, max):
    range_validate(validate_datetime, min, max)
