from datetime import datetime
from typing import Any, List, Optional

from pydantic import ConfigDict

from plurk.enums import AvatarSize, Privacy, Relationship
from plurk.models.base import LenientModel, RespBase
from plurk.utils import parse_time_validator


class FilterSetting(LenientModel):
    porn: int
    anonymous: int
    keywords: Optional[str] = None


class Anniversary(LenientModel):
    years: Optional[int] = None
    days: Optional[int] = None


class Birthday(LenientModel):
    day: Optional[int] = None
    month: Optional[int] = None
    year: Optional[int] = None


class BaseUserData(RespBase):
    """Base class for user data
    """
    id: int
    """A unique user id.
    """
    status: str
    has_profile_image: int
    timeline_privacy: int
    nick_name: str
    display_name: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    avatar: Optional[int] = None
    gender: int
    """Gender of the user.

    `0`: female
    `1`: male
    `2`: not stating or other
    """
    karma: float
    premium: bool
    verified_account: bool
    dateformat: int
    default_lang: str
    friend_list_privacy: str
    name_color: Optional[str] = None
    _version: Optional[str] = None
    birthday: Optional[Birthday] = None

    _parse_date_of_birth = parse_time_validator('date_of_birth')

    @property
    def avatar_url_small(self):
        """Constructed avatar URL. It is recommended to use attribute avatar_small instead.
        """
        return self._get_avatar_url(AvatarSize.SMALL)

    @property
    def avatar_url_medium(self):
        """Constructed avatar URL. It is recommended to use attribute avatar_medium instead.
        """
        return self._get_avatar_url(AvatarSize.MEDIUM)

    @property
    def avatar_url_big(self):
        """Constructed avatar URL. It is recommended to use attribute avatar_big instead.
        """
        return self._get_avatar_url(AvatarSize.BIG)

    def _get_avatar_url(self, size: AvatarSize = AvatarSize.BIG):
        """Construct avatar URL based on UserData and desired image size.

        The rule for getting the URL is described in official API doc: https://www.plurk.com/API
        The actual data returned as for now already includes avatar URLs, so there's no need to
        construct URLs now.
        """
        if not self.avatar:
            raise ValueError(f'user {self.id} does not have an avatar')

        url_template = '{base_url}/{user_id}-{size}{avatar}.{ext}'

        if self.has_profile_image == 1:
            base_url = 'https://avatars.plurk.com'
            user_id = self.id
            if size == AvatarSize.BIG:
                ext = 'jpg'
            else:
                ext = 'gif'
        else:
            base_url = 'https://www.plurk.com/static'
            user_id = 'default'
            ext = 'jpg'

        avatar = self.avatar if (self.has_profile_image == 1 and self.avatar) else ''

        return url_template.format(
            base_url=base_url,
            user_id=user_id,
            size=size.value,
            avatar=avatar,
            ext=ext,
        )


class PublicUserData(BaseUserData):
    full_name: str
    location: str
    timezone: Optional[str] = None
    phone_verified: Optional[int] = None
    """Phone verification status.

    `None`: phone number is not set.
    `0`: phone number is set but not verified
    `1`: phone verified.
    """
    # not sure; only saw None in real data
    bday_privacy: int
    """The privacy setting for displaying birthday.

    `0`: hide birthday
    `1`: show birth date but not birth year
    `2`: show all
    """
    pinned_plurk_id: Optional[int] = None
    background_id: int
    show_ads: bool


class UserData(PublicUserData):
    """Data returned by `/APP/Users/me` endpoint
    """
    plurks_count: int
    response_count: int
    profile_views: int
    avatar_small: str
    avatar_medium: str
    avatar_big: str
    about: str
    about_renderred: str
    page_title: str
    recruited: int
    relationship: Relationship
    friends_count: int
    fans_count: int
    join_date: datetime
    hide_plurks_before: Optional[Any] = None  # not sure; only saw None in real data
    privacy: Privacy
    accept_private_plurk_from: str
    post_anonymous_plurk: bool
    badges: List[str]
    setup_twitter_sync: bool
    filter: FilterSetting
    anniversary: Anniversary
    phone_number: Optional[str] = None
    creature: int
    creature_url: Optional[str] = None
    creature_special: int
    creature_special_url: Optional[str] = None

    _parse_join_date = parse_time_validator('join_date')

    model_config = ConfigDict(use_enum_values=True)


class UpdateAvatarResp(PublicUserData):
    """Data returned by `/APP/Users/updateAvatar` endpoint
    """


class SimpleUserData(BaseUserData):
    """User data in NewPlurk or NewReponse retrieved in user channel data
    """
