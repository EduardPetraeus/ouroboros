def parse_url(url):
    """Parse a URL into its components.

    Returns dict with: scheme, host, port, path, query (dict of params)
    """
    result = {"scheme": None, "host": None, "port": None, "path": None, "query": {}}

    # Extract scheme
    if "://" in url:
        result["scheme"], rest = url.split("://", 1)
    else:
        rest = url

    # Split query string
    if "?" in rest:
        rest, query_string = rest.split("?", 1)
        for param in query_string.split("&"):
            key, value = param.split("=")
            result["query"][key] = value

    # Extract host and port
    if "/" in rest:
        host_part, result["path"] = rest.split("/", 1)
        result["path"] = "/" + result["path"]
    else:
        host_part = rest

    if ":" in host_part:
        host, port = host_part.split(":", 1)
        result["host"] = host
        result["port"] = int(port)
    else:
        result["host"] = host_part
        result["port"] = int(host_part)

    return result
