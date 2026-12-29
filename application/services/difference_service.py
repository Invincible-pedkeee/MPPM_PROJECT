import io
from datetime import datetime, timezone

from rdflib import Graph
from application.cim_profile.conformance import check_difference
from application import store
from application.difference_model import DifferenceModel
from application.shacl_validator.shacl_validator import validate_change


def _read(content: bytes) -> DifferenceModel:
    try:
        return store.load_difference(io.BytesIO(content))
    except Exception as error:
        raise ValueError(f"Invalid difference model: {error}")


def _prepare(model):
    errors = model.check_forward(store.graph, store.version())
    if errors:
        return errors, None
    if model.id == store.version() or any(row["id"] == model.id for row in store.history):
        return ["Version already used"], None
    if any(t in store.graph and t not in model.reverse for t in model.forward):
        return ["Cannot undo an addition that already exists"], None

    after = Graph()
    after += store.graph
    model.apply_forward(after)
    errors = check_difference(store.profile, store.graph, model)
    if not errors and len(store.shapes):
        valid, report = validate_change(after, store.shapes, [model.forward, model.reverse])
        if not valid:
            errors.append(report)
    return errors, after


def check_difference_model(content: bytes) -> dict:
    with store.lock:
        model = _read(content)
        errors, _ = _prepare(model)
        return {"id": model.id, "valid": not errors, "errors": errors}


def apply_forward(content: bytes) -> tuple[list[str], str | None]:
    with store.lock:
        model = _read(content)
        errors, after = _prepare(model)
        if errors:
            return errors, store.version()

        entry = {
            "id": model.id,
            "description": model.description,
            "created": model.created,
            "applied": datetime.now(timezone.utc).isoformat(),
            "file": store.save_difference(content),
        }
        history = store.history + [entry]
        store.save_history(history)
        store.history = history
        store.graph = after
        store.changed()
        return [], store.version()


def apply_reverse() -> tuple[list[str], str | None]:
    with store.lock:
        if not store.history:
            return ["History is empty"], store.version()

        path = store.STORAGE / store.history[-1]["file"]
        model = _read(path.read_bytes())
        errors = model.check_reverse(store.graph, store.version())
        if errors:
            return errors, store.version()

        history = store.history[:-1]
        store.save_history(history)
        store.history = history
        model.apply_reverse(store.graph)
        store.changed()
        return [], store.version()


def get_history(limit: int, offset: int) -> tuple[list[dict], int]:
    with store.lock:
        return store.history[offset:offset + limit], len(store.history)
