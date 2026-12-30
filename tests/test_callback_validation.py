"""Callback data is client-controlled, so picker values are re-validated."""

from datetime import date, timedelta

import pytest

from tcdd_bot.handlers.common import (
    DATE_PICKER_DAYS,
    MAX_PASSENGERS,
    MAX_SELECTED_DATES,
    date_picker_kb,
    parse_pax,
    parse_pick_date,
)

TODAY = date(2026, 6, 1)


def test_pick_date_accepts_window_edges():
    assert parse_pick_date(TODAY.isoformat(), TODAY) == TODAY
    last = TODAY + timedelta(days=DATE_PICKER_DAYS)
    assert parse_pick_date(last.isoformat(), TODAY) == last


@pytest.mark.parametrize(
    "raw",
    [
        (TODAY - timedelta(days=1)).isoformat(),  # past
        (TODAY + timedelta(days=DATE_PICKER_DAYS + 1)).isoformat(),  # beyond picker
        "9999-12-31",
        "not-a-date",
        "",
    ],
)
def test_pick_date_rejects_out_of_window_or_garbage(raw):
    assert parse_pick_date(raw, TODAY) is None


def test_picker_offers_exactly_the_valid_window():
    # Every button the picker renders must pass validation, and the cap must
    # allow selecting all of them.
    kb = date_picker_kb("s_d")
    isos = [
        b.callback_data.split(":")[-1]
        for row in kb.inline_keyboard
        for b in row
        if ":date:" in b.callback_data
    ]
    assert len(isos) == MAX_SELECTED_DATES
    assert all(parse_pick_date(i) is not None for i in isos)


def test_parse_pax_bounds():
    assert parse_pax("1") == 1
    assert parse_pax(str(MAX_PASSENGERS)) == MAX_PASSENGERS
    for raw in ("0", "-1", str(MAX_PASSENGERS + 1), "999", "x", ""):
        assert parse_pax(raw) is None
