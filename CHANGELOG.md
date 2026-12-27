# Changelog

## 0.1.0 (2026-12-27)

### Breaking changes, and how to migrate

| Change | What to do |
| --- | --- |
| Python 3.8, 3.9 and 3.10 are not supported anymore. They reached their end of life. | Use Python 3.11 to 3.15. Older versions keep getting plurk.py 0.0.5 from pip. |
| pydantic 1 → 2. Models are pydantic 2 models. | Your code needs pydantic 2 as well. `.dict()` and `.json()` still work, with a deprecation warning: prefer `.model_dump()` and `.model_dump_json()`. `.dict_original()` is unchanged. |
| httpx → [httpx2](https://github.com/pydantic/httpx2), which Authlib moved to. | If you catch `httpx` errors such as `httpx.TimeoutException`, catch the `httpx2` ones: same names, other module. |
| The message of `RespValidationError` used to be only the model's name. It now also lists the fields. | Do not compare it with `==`. |
| Unexpected data in lists (alerts, friends, cliques) raises `RespValidationError`, not pydantic's `ValidationError`. | Catch `RespValidationError` or `PlurkError`. |
| `plurk.utils.parse_time_validator` returns a pydantic 2 validator. | Only matters if you use it in your own models. |

### Deprecated, still working

- `checkToken()`, `expireToken()`, `checkTime()`: use `check_token()`, `expire_token()`, `check_time()`.
- `Filter.RESPONSED`: use `Filter.RESPONDED`. The old name is an alias. Its `.name` is now `RESPONDED`.

Everything else keeps working, including `set_access_token()`, the unprefixed names in `.env`, and catching Authlib's `OAuthError` during the OAuth flow.

### Fixed

- **Requests with a JSON body or a file were sent empty** when installed from PyPI. Only the `requirements.txt` of the repository installed the patched Authlib fork. The fix is now part of plurk.py, on top of the official Authlib.
- `fetch_access_token()` always failed with `missing_verifier`.
- `plurk_add()` and `plurk_edit()` sent `limited_to: "None"` when `limited_to` was not given.
- Timezone-aware `offset` values are converted to GMT.
- `subscribe_to_user_channel()` retried failed requests without any delay. It now waits 1, 2, 4... up to 60 seconds.
- Channel data that can't be parsed is logged. It used to disappear silently.
- `requirements.txt` could not be installed, because its pins contradicted each other.

### Added

- `Client.from_env()`, `token` and `token_secret` arguments, and `http_options` (timeout, proxy, transport).
- Clients work without a `with` block. Call `close()` / `await aclose()` when done.
- `PlurkError`, the base of all errors, with `status_code` and `response`. Errors and `Filter` can be imported from `plurk`.
- `helpers.iter_updates()` yields new plurks and responses one by one. `max_retries` makes it give up.
- `ids` and `limited_to` accept a single id. Uploads accept `pathlib.Path`.
- Return types on every method, and `py.typed`.
- `AGENTS.md` and `examples/agent_cli.py`.
