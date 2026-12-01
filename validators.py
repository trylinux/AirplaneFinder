"""Small input validators shared by app.py and exploration.py."""


def http_url_error(value, label="URL"):
    """Return None when ``value`` is blank or a plain http(s) link, otherwise
    a message suitable for an API error.

    Every URL the catalog stores ends up in an ``href`` on a public page, so
    anything that is not http/https (``javascript:``, ``data:``, a bare
    hostname) is refused at write time rather than trusted to be escaped at
    render time. Credentials in the URL are refused too: they would be
    published along with the link.
    """
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        return f"{label} must be text."
    # One rule for every stored URL: validation.safe_http_url, which also
    # refuses control characters, embedded whitespace, backslashes and
    # malformed ports. This helper only turns its verdict into a message.
    from validation import safe_http_url
    if safe_http_url(value) is None:
        return f"{label} must be an HTTP or HTTPS link without credentials."
    return None
