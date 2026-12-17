from base64 import b64decode
from calendar import monthrange
from datetime import date
from secrets import randbelow

from utilities.synthetic_aadhaar import fresh_aadhaar


def birth_date_for_age(today, age):
    birth_year = today.year - age
    birth_day = min(today.day, monthrange(birth_year, today.month)[1])
    return today.replace(year=birth_year, day=birth_day)


def generate_registration_data(data, *, attendant_age=35):
    """Build fresh individual and attendant data without changing the JSON template."""
    today = date.today()
    fields = {
        **data["required_individual_fields"],
        "aadhaar_number": fresh_aadhaar(),
        "date_of_birth": birth_date_for_age(today, 71).isoformat(),
        "mobile_number": f"900{randbelow(10_000_000):07d}",
    }
    attendant = {
        **data["registration_attendant"],
        "aadhaar_number": fresh_aadhaar(),
        "district": fields["district"],
        "rural_address": fields["rural_address"],
        "date_of_birth": birth_date_for_age(today, attendant_age).isoformat(),
        "draft_date": today.isoformat(),
        "draft": str(100000 + randbelow(900000)),
    }
    image = data["sample_image"]
    photo = {"name": image["name"], "mimeType": image["mime_type"],
             "buffer": b64decode(image["base64"], validate=True)}
    return fields, attendant, photo


def generate_spouse_data(data, age):
    return {
        **data["couple_test_spouse"],
        "aadhaar_number": fresh_aadhaar(),
        "date_of_birth": birth_date_for_age(date.today(), age).isoformat(),
    }
