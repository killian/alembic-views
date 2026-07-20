# Copyright © 2025, Michael Gorven

from alembic_views.autogenerate import compare_postgresql


def test_single_table_default_schema() -> None:
    # Postgres omits the table name from column clauses for a single-table view.
    sqla_view = "SELECT api_key.id, api_key.secret FROM api_key"
    db_view = "SELECT id, secret FROM api_key"
    assert compare_postgresql(sqla_view, db_view)


def test_single_table_non_default_schema() -> None:
    # The table (and its schema qualifier) is dropped from column clauses, but
    # retained in the FROM clause.
    sqla_view = "SELECT secret.api_key.id, secret.api_key.token FROM secret.api_key"
    db_view = "SELECT id, token FROM secret.api_key"
    assert compare_postgresql(sqla_view, db_view)


def test_union_view_default_schema() -> None:
    # Postgres keeps the (default-schema) table name in column clauses for a
    # multi-table view, so the definitions already match.
    sqla_view = "SELECT a.id FROM a UNION SELECT b.id FROM b"
    db_view = "SELECT a.id FROM a UNION SELECT b.id FROM b"
    assert compare_postgresql(sqla_view, db_view)


def test_union_view_non_default_schema() -> None:
    # SQLAlchemy compiles a non-default-schema table's columns as
    # "schema.table.column", but Postgres reflects the union view's columns as
    # "table.column" (the schema qualifier is dropped, the table name kept).
    sqla_view = (
        "SELECT secret.account_api_key.id, secret.account_api_key.secret "
        "FROM secret.account_api_key "
        "UNION SELECT secret.oauth_key.id, secret.oauth_key.secret "
        "FROM secret.oauth_key"
    )
    db_view = (
        "SELECT account_api_key.id, account_api_key.secret "
        "FROM secret.account_api_key "
        "UNION SELECT oauth_key.id, oauth_key.secret "
        "FROM secret.oauth_key"
    )
    assert compare_postgresql(sqla_view, db_view)


def test_union_view_genuine_change_still_detected() -> None:
    # A real difference must still be reported as changed.
    sqla_view = (
        "SELECT secret.account_api_key.id, secret.account_api_key.secret "
        "FROM secret.account_api_key "
        "UNION SELECT secret.oauth_key.id, secret.oauth_key.secret "
        "FROM secret.oauth_key"
    )
    db_view = (
        "SELECT account_api_key.id "
        "FROM secret.account_api_key "
        "UNION SELECT oauth_key.id "
        "FROM secret.oauth_key"
    )
    assert not compare_postgresql(sqla_view, db_view)
