from application import store
from application.shacl_validator.shacl_validator import load_shapes, validate_graph


def validate(content: bytes) -> dict:
    shapes = load_shapes(content.decode("utf-8-sig"))

    with store.lock:
        conforms, report = validate_graph(store.graph, shapes)

    return {
        "conforms": conforms,
        "report": report
    }


def upload_shapes(content: bytes) -> dict:
    shapes = load_shapes(content.decode("utf-8-sig"))

    with store.lock:
        store.shapes = shapes
        store.save_shapes()

    return {
        "message": "Shapes loaded",
        "triples": len(shapes)
    }
