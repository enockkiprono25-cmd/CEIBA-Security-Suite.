from academic.teaching_engine_v2 import can_handle_question


def test_recognizes_information_security_concepts():
    assert can_handle_question(
        "Explain information security governance."
    )


def test_recognizes_social_engineering():
    assert can_handle_question(
        "Explain social engineering."
    )


def test_recognizes_attack_comparisons():
    assert can_handle_question(
        "Compare passive and active attacks."
    )


def test_recognizes_whole_unit_requests():
    assert can_handle_question(
        "Explain the whole unit."
    )


def test_recognizes_explicit_assignment_requests():
    assert can_handle_question(
        "Help me with the assignment."
    )


def test_routes_database_questions_to_general_engine():
    assert not can_handle_question(
        "Explain database normalization."
    )


def test_routes_python_questions_to_general_engine():
    assert not can_handle_question(
        "Explain Python functions."
    )


def test_personal_data_alone_is_not_an_assignment_request():
    assert not can_handle_question(
        "What is personal data?"
    )
