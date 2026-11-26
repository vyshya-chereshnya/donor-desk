from src.common.db import get_connection

COLUMNS = "id, name, email, country"


def _to_dict(row):
    return {"id": row[0], "name": row[1], "email": row[2], "country": row[3]}


def list_all():
    with get_connection() as conn:
        rows = conn.execute(f"select {COLUMNS} from donors order by id").fetchall()
    return [_to_dict(row) for row in rows]


def get_by_id(donor_id):
    with get_connection() as conn:
        row = conn.execute(
            f"select {COLUMNS} from donors where id = %s",
            (donor_id,),
        ).fetchone()
    return _to_dict(row) if row else None


def create(name, email, country):
    with get_connection() as conn:
        row = conn.execute(
            f"insert into donors (name, email, country) values (%s, %s, %s) returning {COLUMNS}",
            (name, email, country),
        ).fetchone()
    return _to_dict(row)


def update(donor_id, name, email, country):
    with get_connection() as conn:
        row = conn.execute(
            f"""
            update donors
            set name = coalesce(%s, name),
                email = coalesce(%s, email),
                country = coalesce(%s, country)
            where id = %s
            returning {COLUMNS}
            """,
            (name, email, country, donor_id),
        ).fetchone()
    return _to_dict(row) if row else None


def delete(donor_id):
    with get_connection() as conn:
        row = conn.execute(
            "delete from donors where id = %s returning id",
            (donor_id,),
        ).fetchone()
    return row is not None