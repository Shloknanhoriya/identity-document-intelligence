from typing import Dict, List
import re


FIELD_ALIASES = {
    "PERSONAL_NUMBER": "PASSPORT_NUMBER",
    "PASSPORT_NUMBER": "PASSPORT_NUMBER",

    "DOB": "DOB",
    "DATE_OF_BIRTH": "DOB",

    "EXPIRY_DATE": "EXPIRY_DATE",
    "EXPIRY": "EXPIRY_DATE",

    "ISSUE_DATE": "ISSUE_DATE",

    "NAME": "NAME",
    "SURNAME": "SURNAME",

    "NATIONALITY": "NATIONALITY",

    "BIRTH_PLACE": "BIRTH_PLACE",
    "ADDRESS": "ADDRESS",

    "PLACE_OF_ISSUE": "PLACE_OF_ISSUE",
    "ISSUING_AUTHORITY": "ISSUING_AUTHORITY",
}


DATE_FIELDS = {
    "DOB",
    "EXPIRY_DATE",
    "ISSUE_DATE",
}


def canonical_field(field: str) -> str:
    """
    Convert model-specific field names into the canonical schema.
    """

    return FIELD_ALIASES.get(
        str(field).upper(),
        str(field).upper(),
    )


def normalize_text(text: str) -> str:
    """
    Normalize text for comparison.
    """

    return " ".join(
        str(text).strip().upper().split()
    )


def text_similarity(a: str, b: str) -> float:
    """
    Simple token-based Jaccard similarity.
    """

    a_tokens = set(
        normalize_text(a).split()
    )

    b_tokens = set(
        normalize_text(b).split()
    )

    if not a_tokens or not b_tokens:
        return 0.0

    intersection = len(
        a_tokens & b_tokens
    )

    union = len(
        a_tokens | b_tokens
    )

    return intersection / union


# =========================================================
# FIELD-SPECIFIC VALIDATION
# =========================================================

def looks_like_mrz(text: str) -> bool:
    """
    Detect MRZ-like strings.

    MRZ strings contain '<' separators and are usually very long.
    """

    normalized = normalize_text(text)

    if "<" in normalized:
        return True

    if len(normalized) > 40:
        return True

    return False


def looks_like_field_label(text: str) -> bool:
    """
    Reject OCR text that looks like a document field label.
    """

    normalized = normalize_text(text)

    label_fragments = [
        "PASSPORT",
        "PASSEPORT",
        "SURNAME",
        "NOM",
        "FIRST NAME",
        "FIRST NAM",
        "NATIONALITY",
        "NATIONALITE",
        "PLACE OF BIRTH",
        "LIEU DE NAISSANCE",
        "DATE OF ISSUE",
        "DATE DE",
        "PLACE OF ISSUE",
        "LIEU DE",
        "ISSUING COUNTRY",
        "PAYS",
        "TYPE",
    ]

    for fragment in label_fragments:
        if fragment in normalized:
            return True

    return False


def looks_like_date(text: str) -> bool:
    """
    Detect common date patterns.
    """

    normalized = normalize_text(text)

    patterns = [
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        r"\b\d{1,2}\s+[A-Z]{3,9}\s+\d{4}\b",
        r"\b[A-Z]{3,9}\s+\d{4}\b",
        r"\b\d{4}\b",
    ]

    return any(
        re.search(pattern, normalized)
        for pattern in patterns
    )


def looks_like_passport_number(text: str) -> bool:
    """
    Passport/document number should normally contain
    both alphabetic and numeric characters.
    """

    cleaned = re.sub(
        r"[^A-Za-z0-9]",
        "",
        str(text),
    )

    if len(cleaned) < 5:
        return False

    if len(cleaned) > 20:
        return False

    has_letter = any(
        c.isalpha()
        for c in cleaned
    )

    has_digit = any(
        c.isdigit()
        for c in cleaned
    )

    return has_letter and has_digit


def looks_like_person_name(text: str) -> bool:
    """
    Basic validation for names and surnames.
    """

    normalized = normalize_text(text)

    if not normalized:
        return False

    if looks_like_mrz(normalized):
        return False

    if looks_like_field_label(normalized):
        return False

    if looks_like_date(normalized):
        return False

    # Names should not be extremely long.
    if len(normalized) > 50:
        return False

    # Require alphabetic characters.
    if not re.search(
        r"[A-Z]",
        normalized,
    ):
        return False

    # Reject obvious OCR garbage containing too many symbols.
    symbol_count = len(
        re.findall(
            r"[^A-Z .'-]",
            normalized,
        )
    )

    if symbol_count > 3:
        return False

    return True


def looks_like_text_place(text: str) -> bool:
    """
    Validation for nationality, birth place and place of issue.
    """

    normalized = normalize_text(text)

    if not normalized:
        return False

    if looks_like_mrz(normalized):
        return False

    if looks_like_field_label(normalized):
        return False

    if looks_like_date(normalized):
        return False

    if len(normalized) > 60:
        return False

    if not re.search(
        r"[A-Z]",
        normalized,
    ):
        return False

    # Reject strings dominated by punctuation/digits.
    if re.fullmatch(
        r"[\d\s./-]+",
        normalized,
    ):
        return False

    return True


def value_is_valid(
    field: str,
    text: str,
) -> bool:
    """
    Field-specific semantic validation.

    This is deliberately lightweight and explainable.
    """

    field = canonical_field(field)
    text = str(text).strip()

    if not text:
        return False

    if field == "PASSPORT_NUMBER":
        return looks_like_passport_number(text)

    if field in {
        "DOB",
        "ISSUE_DATE",
        "EXPIRY_DATE",
    }:
        return looks_like_date(text)

    if field in {
        "NAME",
        "SURNAME",
    }:
        return looks_like_person_name(text)

    if field in {
        "NATIONALITY",
        "BIRTH_PLACE",
        "PLACE_OF_ISSUE",
        "ISSUING_AUTHORITY",
        "ADDRESS",
    }:
        return looks_like_text_place(text)

    if field == "GENDER":
        return normalize_text(text) in {
            "M",
            "F",
            "X",
            "MALE",
            "FEMALE",
            "01",
            "02",
        }

    return True


# =========================================================
# CANDIDATE QUALITY
# =========================================================

def candidate_quality(
    field: str,
    entity: Dict[str, object],
    source: str,
) -> float:
    """
    Calculate a semantic quality score.

    This score is separate from the model confidence.
    """

    text = str(
        entity.get("text", "")
    )

    confidence = float(
        entity.get(
            "confidence",
            0.0,
        )
    )

    if not value_is_valid(
        field,
        text,
    ):
        return -1.0

    score = confidence

    # Strongly penalize MRZ-like values.
    if looks_like_mrz(text):
        score -= 0.8

    # Slight preference for clean OCR-derived KeyValue values.
    if source == "KeyValue":
        score += 0.10

    # LayoutLM is supporting evidence.
    if source == "LayoutLMv3":
        score -= 0.05

    return score


# =========================================================
# ENTITY FUSION
# =========================================================

def fuse_entities(
    layout_entities: List[Dict[str, object]],
    key_value_entities: List[Dict[str, object]],
    date_entities: List[Dict[str, object]] = None,
) -> List[Dict[str, object]]:
    """
    Fuse LayoutLMv3, KeyValue and Date Reconstruction predictions.

    Priority:

        1. Date Reconstruction
        2. Valid KeyValue
        3. Valid LayoutLMv3

    Confidence alone is NOT sufficient.

    Each candidate is first checked using field-specific
    semantic validation.
    """

    if date_entities is None:
        date_entities = []

    layout_by_field: Dict[
        str,
        List[Dict[str, object]]
    ] = {}

    kv_by_field: Dict[
        str,
        List[Dict[str, object]]
    ] = {}

    date_by_field: Dict[
        str,
        List[Dict[str, object]]
    ] = {}

    # =====================================================
    # Normalize LayoutLMv3
    # =====================================================

    for entity in layout_entities:

        if "type" not in entity:
            continue

        field = canonical_field(
            entity["type"]
        )

        layout_by_field.setdefault(
            field,
            []
        ).append(entity)

    # =====================================================
    # Normalize KeyValue
    # =====================================================

    for entity in key_value_entities:

        if "label" not in entity:
            continue

        field = canonical_field(
            entity["label"]
        )

        kv_by_field.setdefault(
            field,
            []
        ).append(entity)

    # =====================================================
    # Normalize Date Reconstruction
    # =====================================================

    for entity in date_entities:

        field = entity.get(
            "field"
        )

        if field is None:
            field = entity.get(
                "type"
            )

        if field is None:
            continue

        field = canonical_field(
            field
        )

        date_by_field.setdefault(
            field,
            []
        ).append(entity)

    # =====================================================
    # All fields
    # =====================================================

    all_fields = (
        set(layout_by_field)
        | set(kv_by_field)
        | set(date_by_field)
    )

    fused = []

    # =====================================================
    # Process each field
    # =====================================================

    for field in sorted(
        all_fields
    ):

        layout_candidates = (
            layout_by_field.get(
                field,
                []
            )
        )

        kv_candidates = (
            kv_by_field.get(
                field,
                []
            )
        )

        date_candidates = (
            date_by_field.get(
                field,
                []
            )
        )

        # =================================================
        # 1. DATE RECONSTRUCTION
        # =================================================

        if (
            field in DATE_FIELDS
            and date_candidates
        ):

            valid_dates = [
                candidate
                for candidate in date_candidates
                if value_is_valid(
                    field,
                    candidate.get(
                        "text",
                        "",
                    ),
                )
            ]

            if valid_dates:

                best_date = max(
                    valid_dates,
                    key=lambda x: float(
                        x.get(
                            "confidence",
                            0.0,
                        )
                    ),
                )

                fused.append({
                    "type": field,
                    "text": str(
                        best_date["text"]
                    ),
                    "confidence": round(
                        float(
                            best_date.get(
                                "confidence",
                                0.90,
                            )
                        ),
                        4,
                    ),
                    "source": "DateReconstruction",
                })

                continue

        # =================================================
        # 2. KEY-VALUE
        # =================================================

        valid_kv = [
            entity
            for entity in kv_candidates
            if value_is_valid(
                field,
                entity.get(
                    "text",
                    "",
                ),
            )
        ]

        if valid_kv:

            kv_best = max(
                valid_kv,
                key=lambda entity:
                candidate_quality(
                    field,
                    entity,
                    "KeyValue",
                ),
            )

            kv_text = str(
                kv_best["text"]
            )

            kv_confidence = float(
                kv_best.get(
                    "confidence",
                    0.0,
                )
            )

            # ---------------------------------------------
            # Check LayoutLM agreement
            # ---------------------------------------------

            agreement = False

            layout_agreement_confidence = 0.0

            for layout in layout_candidates:

                if not value_is_valid(
                    field,
                    layout.get(
                        "text",
                        "",
                    ),
                ):
                    continue

                similarity = text_similarity(
                    kv_text,
                    str(
                        layout.get(
                            "text",
                            "",
                        )
                    ),
                )

                if similarity >= 0.50:

                    agreement = True

                    layout_agreement_confidence = max(
                        layout_agreement_confidence,
                        float(
                            layout.get(
                                "confidence",
                                0.0,
                            )
                        ),
                    )

            # ---------------------------------------------
            # Confidence fusion
            # ---------------------------------------------

            if agreement:

                final_confidence = min(
                    0.99,
                    max(
                        kv_confidence,
                        layout_agreement_confidence,
                    ) + 0.05,
                )

                source = (
                    "KeyValue+LayoutLMv3"
                )

            else:

                final_confidence = min(
                    0.95,
                    kv_confidence + 0.02,
                )

                source = "KeyValue"

            fused.append({
                "type": field,
                "text": kv_text,
                "confidence": round(
                    final_confidence,
                    4,
                ),
                "source": source,
            })

            continue

        # =================================================
        # 3. LAYOUTLM FALLBACK
        # =================================================

        valid_layout = [
            entity
            for entity in layout_candidates
            if value_is_valid(
                field,
                entity.get(
                    "text",
                    "",
                ),
            )
        ]

        # Only allow reasonably confident LayoutLM
        # predictions to become standalone entities.
        valid_layout = [
            entity
            for entity in valid_layout
            if float(
                entity.get(
                    "confidence",
                    0.0,
                )
            ) >= 0.80
        ]

        if valid_layout:

            best_layout = max(
                valid_layout,
                key=lambda entity:
                candidate_quality(
                    field,
                    entity,
                    "LayoutLMv3",
                ),
            )

            layout_confidence = float(
                best_layout.get(
                    "confidence",
                    0.0,
                )
            )

            fused.append({
                "type": field,
                "text": str(
                    best_layout["text"]
                ),
                "confidence": round(
                    layout_confidence * 0.90,
                    4,
                ),
                "source": "LayoutLMv3",
            })

    # =====================================================
    # Remove semantic duplicates
    # =====================================================

    place_of_issue_values = {
        normalize_text(
            entity["text"]
        )
        for entity in fused
        if entity["type"]
        == "PLACE_OF_ISSUE"
    }

    cleaned = []

    for entity in fused:

        if (
            entity["type"]
            == "ISSUING_AUTHORITY"
            and normalize_text(
                entity["text"]
            )
            in place_of_issue_values
        ):
            continue

        cleaned.append(entity)

    return cleaned