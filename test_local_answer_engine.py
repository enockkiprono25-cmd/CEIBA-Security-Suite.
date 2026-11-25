import pytest

from academic.local_answer_engine import generate_local_answer


DBMS_CONTEXT = """
[Source: PAGE 2]
A database is an organized collection of related data.
A Database Management System (DBMS) is software used
to create, manage, retrieve and manipulate data stored
in a database.

[Source: PAGE 3]
The primary purpose of a DBMS is to provide an efficient
and organized way of storing and accessing information.

[Source: PAGE 4]
Database normalization is the process of organizing
data into tables to reduce redundancy and improve
data integrity.

[Source: PAGE 5]
A primary key uniquely identifies each record in a table.
A foreign key establishes a relationship between tables
by referencing the primary key of another table.
"""


def test_normalization_answer_focuses_on_normalization():
    answer = generate_local_answer(
        "What is database normalization?",
        DBMS_CONTEXT
    )

    assert "organizing data into tables" in " ".join(answer.split())
    assert "reduce redundancy" in answer
    assert "PAGE 4" in answer

    assert "A database is an organized collection" not in answer


def test_primary_key_answer_focuses_on_primary_key():
    answer = generate_local_answer(
        "Explain the purpose of a primary key.",
        DBMS_CONTEXT
    )

    assert "uniquely identifies each record" in answer
    assert "PAGE 5" in answer

    assert "primary purpose of a DBMS" not in answer


def test_foreign_key_answer_explains_relationship():
    answer = generate_local_answer(
        "How does a foreign key relate to another table?",
        DBMS_CONTEXT
    )

    assert "foreign key establishes a relationship" in answer
    assert "referencing the primary key" in answer
    assert "PAGE 5" in answer


def test_answer_preserves_source_references():
    answer = generate_local_answer(
        "What is database normalization?",
        DBMS_CONTEXT
    )

    assert "Sources:" in answer
    assert "PAGE 4" in answer


def test_empty_question_is_rejected():
    with pytest.raises(ValueError):
        generate_local_answer("", DBMS_CONTEXT)


def test_non_text_context_is_rejected():
    with pytest.raises(ValueError):
        generate_local_answer("Explain normalization", None)


def test_empty_context_returns_insufficient_evidence_message():
    answer = generate_local_answer(
        "Explain database normalization",
        ""
    )

    assert "couldn't find relevant information" in answer.lower()

def test_answer_includes_relevant_following_explanation():
    context = """
[Source: PAGE 3]
Python functions are reusable blocks of code that perform
specific tasks. They can accept parameters and return values.
"""

    answer = generate_local_answer(
        "Explain Python functions.",
        context
    )

    normalized_answer = " ".join(answer.split())

    assert "reusable blocks of code" in normalized_answer
    assert "accept parameters" in normalized_answer
    assert "return values" in normalized_answer
    assert "PAGE 3" in answer
