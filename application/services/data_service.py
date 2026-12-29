from rdflib import Dataset, Graph, URIRef
from rdflib.util import guess_format

from application import store

FORMATS: dict[str, tuple[str, str]] = {
    "xml": ("pretty-xml", "application/rdf+xml"),
    "ttl": ("turtle", "text/turtle"),
    "nt": ("nt", "application/n-triples"),
    "trig": ("trig", "application/trig"),
    "nq": ("nquads", "application/n-quads"),
}


def upload_data(file_name: str, content: bytes) -> dict:
    rdf_format = guess_format(file_name)

    if rdf_format not in ("xml", "turtle", "nt"):
        raise ValueError("Unsupported input format")

    graph = Graph()
    graph.parse(data=content, format=rdf_format, publicID=store.BASE_URI)
    store.profile.apply_datatypes(graph)

    store.graph = graph
    store.history.clear()
    store.changed()
    store.save_model()
    store.save_history(store.history)

    return {"message": "Model loaded", "triples": len(graph)}



def get_data(url_format: str) -> tuple[str, str]:
    if url_format not in FORMATS:
        raise ValueError("Unsupported output format")

    rdf_format, content_type = FORMATS[url_format]

    with store.lock:
        return _serialize(rdf_format), content_type


def _serialize(rdf_format: str) -> str:
    if rdf_format in ("trig", "nquads"):
        dataset = Dataset()
        graph = dataset.graph(URIRef(store.BASE_URI))
        graph += store.graph
        return dataset.serialize(format=rdf_format)

    return store.graph.serialize(format=rdf_format)
