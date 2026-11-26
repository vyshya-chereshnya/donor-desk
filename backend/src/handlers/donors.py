import json

import psycopg

from src.common.auth import authenticate
from src.common.responses import ok, error
from src.repositories import donors as donors_repo


# ---------- helpers ----------

def _parse_id(event):
    try:
        return int(event["pathParameters"]["id"]), None
    except ValueError:
        return None, error("id must be a number", 400)


def _parse_body(event):
    body = event.get("body")
    if body is None:
        return None, error("Body is empty", 400)
    try:
        return json.loads(body), None
    except json.JSONDecodeError:
        return None, error("Body should be in JSON format", 400)


# ---------- handlers ----------

def list_donors(event, context):
    claims, auth_error = authenticate(event)
    if auth_error:
        return auth_error

    return ok({"donors": donors_repo.list_all()})


def get_donor(event, context):
    claims, auth_error = authenticate(event)
    if auth_error:
        return auth_error

    donor_id, id_error = _parse_id(event)
    if id_error:
        return id_error

    donor = donors_repo.get_by_id(donor_id)
    if donor is None:
        return error("Donor not found", 404)
    return ok(donor)


def add_donor(event, context):
    claims, auth_error = authenticate(event)
    if auth_error:
        return auth_error

    data, body_error = _parse_body(event)
    if body_error:
        return body_error

    name = data.get("name")
    if not name or not name.strip():
        return error("Name is required", 400)

    try:
        donor = donors_repo.create(name, data.get("email"), data.get("country"))
    except psycopg.errors.UniqueViolation:
        return error("A donor with this email already exists", 409)
    return ok(donor, 201)


def update_donor(event, context):
    claims, auth_error = authenticate(event)
    if auth_error:
        return auth_error

    donor_id, id_error = _parse_id(event)
    if id_error:
        return id_error

    data, body_error = _parse_body(event)
    if body_error:
        return body_error

    name = data.get("name")
    if name is not None and not name.strip():
        return error("Name can't be empty", 400)

    try:
        donor = donors_repo.update(donor_id, name, data.get("email"), data.get("country"))
    except psycopg.errors.UniqueViolation:
        return error("A donor with this email already exists", 409)
    if donor is None:
        return error("Donor not found", 404)
    return ok(donor)


def delete_donor(event, context):
    claims, auth_error = authenticate(event)
    if auth_error:
        return auth_error

    donor_id, id_error = _parse_id(event)
    if id_error:
        return id_error

    try:
        deleted = donors_repo.delete(donor_id)
    except psycopg.errors.ForeignKeyViolation:
        return error("Donor has donations and can't be deleted", 409)
    if not deleted:
        return error("Donor not found", 404)
    return ok({"id": donor_id})