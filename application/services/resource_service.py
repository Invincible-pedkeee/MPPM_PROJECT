from rdflib import RDF, URIRef
from rdflib.term import Node

from application import store
from application.cim_profile.cim_profile import local_name


def _subject(uid: str) -> URIRef:
    return URIRef(f"{store.BASE_URI}#{uid}")


def _describe(subject: URIRef) -> dict:
    resource = {
        "uid": local_name(subject),
        "type": local_name(store.graph.value(subject, RDF.type)),
        "attributes": {},
        "associations": {},
        "enumerations": {},
    }

    for prop, value in store.graph.predicate_objects(subject):
        if prop == RDF.type:
            continue
        name = local_name(prop)
        match store.profile.property_kind(prop):
            case "primitive" | "datatype":
                resource["attributes"][name] = value.toPython()
            case "enumeration":
                resource["enumerations"][name] = local_name(value)
            case "association":
                resource["associations"][name] = local_name(value)
    return resource


def get_values(uid: str) -> dict | None:
    # Čitanje jednog resursa, ili None ako ga nema u modelu.
    with store.lock:
        subject = _subject(uid)

        if (subject, None, None) not in store.graph:
            return None

        return _describe(subject)


def get_extent_values(uid: str) -> list[dict] | None:
    # Čitanje niza resursa za isti tip entiteta, ili None ako ga nema u modelu.
    with store.lock:
        resource_type = store.graph.value(_subject(uid), RDF.type)

        if resource_type is None:
            return None

        subjects = store.graph.subjects(RDF.type, resource_type)

        return [_describe(node) for node in sorted(subjects)]


def get_related_values(uid: str) -> list[dict] | None:
    # Čitanje referenciranog resursa, ili None ako ga nema u modelu.
    with store.lock:
        subject = _subject(uid)

        if (subject, None, None) not in store.graph:
            return None

        related = set()

        for prop, value in store.graph.predicate_objects(subject):
            if prop != RDF.type and store.profile.property_kind(prop) == "association":
                if isinstance(value, URIRef) and (value, RDF.type, None) in store.graph:
                    related.add(value)

        for node, prop in store.graph.subject_predicates(subject):
            if prop != RDF.type and store.profile.property_kind(prop) == "association":
                related.add(node)

        return [_describe(node) for node in sorted(related)]


def _follow(nodes: set[URIRef], association: str, predicates: set[Node]) -> set[URIRef]:
    linked: set[Node] = set()
    for prop in predicates:
        if local_name(prop) != association:
            continue
        for node in nodes:
            linked.update(store.graph.objects(node, prop))
            linked.update(store.graph.subjects(prop, node))
    resources: set[URIRef] = set()
    for node in linked:
        if isinstance(node, URIRef):
            resources.add(node)
    return resources


def get_descendent_values(
    sources: list[str], path: list[str], tail: list[str], properties: list[str]) -> list[dict]:
    with store.lock:
        nodes: set[URIRef] = set()
        for uid in sources:
            subject = _subject(uid)
            if (subject, None, None) in store.graph:
                nodes.add(subject)

        predicates = set(store.graph.predicates())
        for association in path:
            nodes = _follow(nodes, association, predicates)

        found = set(nodes)
        newly_found = nodes
        while tail and newly_found:
            next_nodes: set[URIRef] = set()
            for association in tail:
                next_nodes.update(_follow(newly_found, association, predicates))
            newly_found = next_nodes.difference(found)
            found.update(newly_found)

        resources: list[dict] = []
        for node in sorted(found):
            resources.append(_describe(node))
        
        if properties:
            for resource in resources:
                for group in ("attributes", "associations", "enumerations"):
                    resource[group] = {
                        name: value for name, value in resource[group].items()
                        if name in properties
                    }

        return resources
