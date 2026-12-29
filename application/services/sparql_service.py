from application import store
    
def query_graph(query: str, page_limit: int, page_offset: int) -> bytes:
    with store.lock:
        result = store.graph.query(query)

        if result.type == "SELECT":
            result.bindings = result.bindings[page_offset:page_offset + page_limit]
        elif result.type != "ASK":
            raise ValueError("Only SELECT and ASK queries are supported")

        return result.serialize(format="json")
