import re
from typing import Dict, List


FIELD_LABEL_WORDS = {
    "passport",
    "passeport",
    "passport no",
    "surname",
    "nom",
    "first name",
    "given name",
    "nationality",
    "date of birth",
    "birth",
    "place of birth",
    "date of issue",
    "place of issue",
    "issuing authority",
    "expiry",
    "type",
    "gender",
    "sex",
}


def normalize_text(text: str) -> str:
    return " ".join(
        str(text).strip().lower().split()
    )


def looks_like_field_label(text: str) -> bool:
    """
    Detect OCR text that is actually a document field label
    rather than a field value.

    Do not classify every '/' containing string as a label.
    Passport values can also contain '/' such as bilingual
    nationality values.
    """

    normalized = normalize_text(text)

    # Exact known labels.
    for label in FIELD_LABEL_WORDS:
        if normalized == label:
            return True

    # Handle bilingual field labels more carefully.
    #
    # Examples:
    #   "Surname/Nom"
    #   "Nationality/Nationalite"
    #   "Date of issue/Date de delivrance"
    #
    # We only treat a slash-containing value as a label when
    # one side contains a known field-label phrase.
    if "/" in normalized and len(normalized) < 80:

        parts = [
            part.strip()
            for part in normalized.split("/")
            if part.strip()
        ]

        for part in parts:
            for label in FIELD_LABEL_WORDS:
                if part == label:
                    return True

                if label in part and len(label) >= 4:
                    return True

    return False


def valid_passport_number(text: str) -> bool:
    cleaned = re.sub(
        r"[^A-Za-z0-9]",
        "",
        str(text),
    )

    return (
        len(cleaned) >= 5
        and any(c.isalpha() for c in cleaned)
        and any(c.isdigit() for c in cleaned)
    )


def valid_date(text: str) -> bool:
    """
    Conservative date validation.

    Accept:
        01/08/1996
        01-08-1996
        01 AUG 1996
        AUG 1996

    Do not accept a bare four-digit year.
    """

    text = str(text).strip().upper()

    patterns = [
        r"^\d{1,2}[/-]\d{1,2}[/-]\d{2,4}$",
        r"^\d{1,2}\s+[A-Z]{3,9}\s+\d{4}$",
        r"^[A-Z]{3,9}\s+\d{4}$",
    ]

    return any(
        re.fullmatch(pattern, text)
        for pattern in patterns
    )


def valid_gender(text: str) -> bool:
    return str(text).strip().upper() in {
        "M",
        "F",
        "X",
        "MALE",
        "FEMALE",
    }


def validate_entity(
    entity: Dict[str, object],
) -> bool:
    """
    Field-specific validation.
    """

    field = str(
        entity["type"]
    ).upper()

    text = str(
        entity["text"]
    ).strip()

    if not text:
        return False

    if looks_like_field_label(text):
        return False

    if field in {
        "PASSPORT_NUMBER",
        "PERSONAL_NUMBER",
    }:
        return valid_passport_number(text)

    if field in {
        "DOB",
        "ISSUE_DATE",
        "EXPIRY_DATE",
    }:
        return valid_date(text)

    if field == "GENDER":
        return valid_gender(text)

    return True


def validate_entities(
    entities: List[Dict[str, object]],
) -> List[Dict[str, object]]:
    """
    Remove clearly invalid final predictions.
    """

    return [
        entity
        for entity in entities
        if validate_entity(entity)
    ]