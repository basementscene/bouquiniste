import pytest

from bouquiniste.bronze import HEADER, OLD_HEADER, parse_rows, to_text

BOOK = ["Silva, Ana", '"A Casa"', "Editora X", 1966.0, "", 1.0, "Set.2024"]


@pytest.mark.parametrize("header", [HEADER, OLD_HEADER])
def test_both_known_headers_give_the_same_columns(header):
    assert parse_rows([header, BOOK]) == [
        {
            "author": "Silva, Ana",
            "title": '"A Casa"',
            "publisher": "Editora X",
            "year": "1966",
            "themes": None,
            "quantity": "1",
            "month_added": "Set.2024",
            "source_row": 2,
        }
    ]


@pytest.mark.parametrize(
    "header",
    [
        ["Título", "Autor", *HEADER[2:]],
        [*HEADER, "Preço"],
        HEADER[:-1],
        ["", *HEADER[1:]],
    ],
)
def test_any_other_header_is_an_error(header):
    with pytest.raises(ValueError, match="column names"):
        parse_rows([header, BOOK])


def test_empty_rows_are_left_out_but_still_counted_in_the_row_number():
    rows = parse_rows([HEADER, BOOK, [""] * 7, BOOK])
    assert [row["source_row"] for row in rows] == [2, 4]


def test_row_with_only_a_quantity_is_kept():
    assert len(parse_rows([HEADER, ["", "", "", "", "", 3.0, "Set.2024"]])) == 1


def test_value_outside_the_known_columns_is_an_error():
    with pytest.raises(ValueError, match="row 2"):
        parse_rows([[*HEADER, ""], [*BOOK, "note"]])


def test_file_without_rows_is_an_error():
    with pytest.raises(ValueError, match="no rows"):
        parse_rows([HEADER])


@pytest.mark.parametrize(
    ("cell", "text"), [(1966.0, "1966"), (1.5, "1.5"), (0.0, "0"), (" a ", " a "), ("", None)]
)
def test_text_keeps_the_value_as_it_was_typed(cell, text):
    assert to_text(cell) == text
