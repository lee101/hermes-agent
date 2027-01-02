# Jinja2 3.1.6

Drafted from `jinja2.utils.htmlsafe_json_dumps` via py2mojo. The Mojo
function escapes four characters in one pass over already serialized JSON.
It does not serialize objects, implement Markup or handle attribute quoting.
The differential test uses the same JSON dumper for both paths.
