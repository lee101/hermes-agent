def is_body_allowed_for_status_code(status_code: Int) -> Bool:
    return (
        status_code >= 200
        and status_code != 204
        and status_code != 205
        and status_code != 304
    )
