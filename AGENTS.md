# plurk.py for agents

Python SDK for the Plurk API 2.0. Python 3.11 to 3.15. `pip install plurk.py`, then `import plurk`.

## Try it now

No account or network needed. Prints JSON:

```shell
python examples/agent_cli.py --offline me
python examples/agent_cli.py --offline timeline --limit 2
python examples/agent_cli.py --help
```

Drop `--offline` to use a real account. `post` and `reply` are dry runs unless `--send` is given.

## Credentials

Set `PLURK_APP_KEY`, `PLURK_APP_SECRET`, `PLURK_TOKEN` and `PLURK_TOKEN_SECRET`, in the environment or in a `.env` file. Never print or commit them.

Without a token, a person has to open a URL once: run `python examples/quickstart.py`.

## Use it

```python
from plurk import Client, PlurkError, Qualifier

with Client.from_env('.env') as client:
    me = client.users.me()
    print(me.id, me.nick_name)

    page = client.timeline.get_plurks(limit=5)
    for plurk in page.plurks:
        print(plurk.plurk_id, plurk.posted, plurk.content_raw)

    try:
        new = client.timeline.plurk_add('Hello', qualifier=Qualifier.SAYS)
        client.responses.response_add(new.plurk_id, 'First response')
    except PlurkError as exc:
        print(exc.status_code, exc)
```

`AsyncClient` has the same methods. Await every call:

```python
import asyncio
from plurk import AsyncClient

async def main():
    async with AsyncClient.from_env('.env') as client:
        me = await client.users.me()
        print(me.nick_name)

asyncio.run(main())
```

| Task | Call |
| --- | --- |
| Current user | `client.users.me()` |
| Own profile with latest plurks | `client.profile.get_own_profile()` |
| Timeline, unread, someone's public plurks | `client.timeline.get_plurks()`, `.get_unread_plurks()`, `.get_public_plurks(user_id)` |
| One plurk | `client.timeline.get_plurk(plurk_id).plurk` |
| Post, edit, delete | `client.timeline.plurk_add(content)`, `.plurk_edit(plurk_id, content)`, `.plurk_delete(plurk_id)` |
| Upload an image, then post its URL | `client.timeline.upload_picture(path).full` |
| Like, replurk, mute, mark as read | `client.timeline.favorite_plurks(ids)`, `.replurk(ids)`, `.mute_plurks(ids)`, `.mark_as_read(ids)` |
| Read, add, delete responses | `client.responses.get(plurk_id).responses`, `.response_add(plurk_id, content)`, `.response_delete(plurk_id, response_id)` |
| Search | `client.plurk_search.search(query).plurks`, `client.user_search.search(query).users` |
| Friends, fans | `client.friends_fans.get_friends_by_offset(user_id)`, `.get_fans_by_offset(user_id)` |
| Notifications | `client.alerts.get_active()`, `.get_history()` |
| Live updates, never ends | `for entry in client.helpers.iter_updates():` |
| Is the token valid | `client.check_token()` |

Things that are easy to get wrong:

- `ids` and `limited_to` take one id or a list of ids.
- `content_raw` is what the user typed. `content` is HTML.
- Times are GMT, in `datetime` objects without a time zone.
- Next page: `get_plurks(offset=page.plurks[-1].posted)`.
- Every error of the library is a `PlurkError`: `AuthenticationError` (401, 403), `BadRequestError` (400), `ServerError` (5xx), `UnknownError` (other), `RespValidationError` (unexpected data), `OAuthFlowError`. Network failures are `httpx2.TransportError`.
- `plurk_delete` reports success even if nothing was deleted. Call `get_plurk` to be sure: it raises `BadRequestError` when the plurk is gone.
- `client.profile.get_public_profile()` does not work: the endpoint returns 404.
- To test your own code offline, pass `http_options={'transport': httpx2.MockTransport(handler)}`, as `examples/agent_cli.py` does.

## Work on this repository

- `make test` and `make lint`; `make check` before a release. They create `.venv_test`.
- `src/plurk/apis` and `src/plurk/async_apis` mirror each other. Change both, and test both.
- `tests/test_wire.py` checks what is really sent, against a local server. Extend it when you touch `clients/oauth.py`: mocked responses do not notice an empty request body.
- Dependencies and Python versions are declared in `pyproject.toml` only. `tests/test_project.py` keeps the README and CI in line.
- Note breaking changes in `CHANGELOG.md`.
- `.github/workflows/python-publish.yml` uploads to PyPI when a GitHub release is published. Never create a release, or upload, unless a maintainer asks for it: a version on PyPI can't be replaced.
