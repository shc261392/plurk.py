import json
import re
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Iterable, Optional, Union

from pydantic import TypeAdapter, ValidationError, field_validator

from plurk.exceptions import RespValidationError, describe_validation_error

PLURK_DATETIME_FORMAT = '%a, %d %b %Y %H:%M:%S GMT'


def build_params(**kwargs):
    """Return a dict built from non-null kwargs.

    If a kwarg is an Enum, the value of enum will be used for building the params.
    Used for building query params or request body.
    """
    ret = {}
    for k, v in kwargs.items():
        if v is None:
            continue
        if isinstance(v, Enum):
            ret[k] = v.value
        else:
            ret[k] = v
    return ret


def format_ids(ids: Union[int, Iterable[int], None]) -> Optional[str]:
    """Format one or many ids as the stringified JSON list the Plurk API expects.

    `None` stays `None`, so `build_params` leaves the parameter out of the request.
    """
    if ids is None:
        return None
    if isinstance(ids, int):
        ids = [ids]
    return json.dumps([int(i) for i in ids])


def format_offset(offset: Union[str, datetime, None]) -> Optional[str]:
    """Format an offset as `YYYY-mm-DDTHH:MM:SS`.

    Plurk times are GMT. Timezone-aware datetimes are converted; naive ones are taken as GMT.
    """
    if isinstance(offset, datetime):
        if offset.tzinfo is not None:
            offset = offset.astimezone(timezone.utc)
        return offset.strftime('%Y-%m-%dT%H:%M:%S')
    return offset


def format_as_plurk_time(dt: datetime):
    """Return a date string in the format the Plurk API's responses use.
    """
    return dt.strftime(PLURK_DATETIME_FORMAT)


def parse_plurk_time(date_string: Union[str, datetime, None]):
    """Parse the date string used in Plurk API's responses into datetime object.

    The utility function exists because Plurk API does not use ISO8601 datetime format.
    """
    if not date_string:
        return None
    if isinstance(date_string, datetime):
        return date_string
    return datetime.strptime(date_string, PLURK_DATETIME_FORMAT)


def parse_time_validator(field: str):
    """Used for Pydantic models to parse datetime fields before the other validators.

    Setting up the validators to avoid 'invalid datetime format' when initializing a
    model with datetime fields from Plurk API's response data.

    Usage example:

    class UserData(BaseModel):

        join_date: datetime

        _parse_join_date = parse_time_validator('join_date')
    """
    return field_validator(field, mode='before')(parse_plurk_time)


def parse_resp_as(type_: Any, obj: Any) -> Any:
    """Validate `obj` as `type_`, for responses that are not a single model (ex. a list of models)
    """
    try:
        return TypeAdapter(type_).validate_python(obj)
    except ValidationError as exc:
        raise RespValidationError(describe_validation_error(exc)) from exc


def read_jsonp(jsonp_str: str):
    json_str_match = re.match('.*?({.*}).*', jsonp_str)
    if json_str_match:
        try:
            return json.loads(json_str_match.group(1))
        except json.decoder.JSONDecodeError:
            pass
    raise ValueError('Input is not a valid JSONP string')
