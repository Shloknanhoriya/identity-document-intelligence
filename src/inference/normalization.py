import re
from typing import Dict


# =========================================================
# Common OCR corrections
# =========================================================

OCR_CORRECTIONS = {
    "CANNIDAN": "CANADIAN",
    "CANADIENNE": "CANADIAN",
}


# =========================================================
# Basic text normalization
# =========================================================

def normalize_text(text: str) -> str:
    """
    Basic normalization shared by all fields.

    Examples:
        "  SARAH   " -> "SARAH"
        "martin"     -> "MARTIN"
    """

    return " ".join(
        str(text).strip().upper().split()
    )


# =========================================================
# Nationality normalization
# =========================================================

def normalize_nationality(text: str) -> str:
    """
    Normalize OCR nationality values.

    Passport documents may contain bilingual values such as:

        CANNIDAN/CANADIENNE

    OCR can also introduce small spelling errors.

    The function attempts to produce a canonical English
    nationality value.
    """

    text = normalize_text(text)

    if not text:
        return text

    # Split bilingual values.
    parts = [
        part.strip()
        for part in re.split(r"[/|]", text)
        if part.strip()
    ]

    normalized_parts = []

    for part in parts:

        corrected = OCR_CORRECTIONS.get(
            part,
            part,
        )

        normalized_parts.append(
            corrected
        )

    # If multiple bilingual values resolve to the same
    # nationality, return only one value.
    unique_values = []

    for value in normalized_parts:

        if value not in unique_values:
            unique_values.append(value)

    if not unique_values:
        return text

    return unique_values[0]


# =========================================================
# Passport number
# =========================================================

def normalize_passport_number(text: str) -> str:
    """
    Normalize passport/document numbers.

    Only remove whitespace and separators.
    Do not aggressively change characters because
    letters and digits are meaningful.
    """

    text = normalize_text(text)

    return re.sub(
        r"[\s\-]",
        "",
        text,
    )


# =========================================================
# Date normalization
# =========================================================

def normalize_date(text: str) -> str:
    """
    Normalize date formatting while preserving the
    reconstructed date value.
    """

    text = normalize_text(text)

    # Collapse repeated whitespace.
    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text


# =========================================================
# General identity-field normalization
# =========================================================

def normalize_identity_text(text: str) -> str:
    """
    Normalize ordinary identity fields such as:

        NAME
        SURNAME
        BIRTH_PLACE
        PLACE_OF_ISSUE
    """

    text = normalize_text(text)

    # Remove accidental leading/trailing punctuation.
    text = re.sub(
        r"^[^\w]+|[^\w]+$",
        "",
        text,
    )

    # Collapse repeated whitespace.
    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text


# =========================================================
# Field-aware normalization
# =========================================================

def normalize_field(
    field: str,
    text: str,
) -> str:
    """
    Apply field-specific normalization.

    The function intentionally keeps normalization
    conservative so that OCR information is not
    accidentally destroyed.
    """

    field = str(field).upper()

    if field == "NATIONALITY":
        return normalize_nationality(text)

    if field in {
        "PASSPORT_NUMBER",
        "PERSONAL_NUMBER",
    }:
        return normalize_passport_number(text)

    if field in {
        "DOB",
        "DATE_OF_BIRTH",
        "ISSUE_DATE",
        "EXPIRY_DATE",
    }:
        return normalize_date(text)

    return normalize_identity_text(text)


# =========================================================
# Normalize complete entity
# =========================================================

def normalize_entity(
    entity: Dict[str, object],
) -> Dict[str, object]:
    """
    Normalize one extracted entity.

    The original entity dictionary is copied so that
    upstream inference results are not modified in-place.
    """

    normalized = dict(entity)

    field = str(
        normalized.get("type", "")
    )

    text = str(
        normalized.get("text", "")
    )

    normalized["text"] = normalize_field(
        field,
        text,
    )

    return normalized


# =========================================================
# Normalize entity list
# =========================================================

def normalize_entities(
    entities,
):
    """
    Normalize all validated entities.
    """

    return [
        normalize_entity(entity)
        for entity in entities
    ]