from typing import Annotated, List, Union

from pydantic import Field

from plurk.async_apis.base import BaseApi
from plurk.exceptions import validate_resp
from plurk.models import (ActionResp, FriendshipAcceptedAlert,
                          FriendshipPendingAlert, FriendshipRequestAlert,
                          MentionedAlert, MyRespondedAlert, NewFanAlert,
                          NewFriendAlert, PlurkLikedAlert, PlurkReplurkedAlert,
                          PrivatePlurkAlert)
from plurk.utils import build_params, parse_resp_as

Alert = Annotated[
    Union[
        FriendshipAcceptedAlert, FriendshipPendingAlert, FriendshipRequestAlert,
        MentionedAlert, MyRespondedAlert, NewFanAlert, NewFriendAlert, PlurkLikedAlert,
        PlurkReplurkedAlert, PrivatePlurkAlert
    ],
    Field(discriminator='type')
]


class Alerts(BaseApi):
    async def get_active(self) -> List[Alert]:
        """Return a JSON list of current active alerts.
        """
        endpoint = f'{self.client.base_url}/APP/Alerts/getActive'
        resp = await self.client.http_client.get(endpoint)
        validate_resp(resp)
        return parse_resp_as(List[Alert], resp.json())

    async def get_history(self) -> List[Alert]:
        """Return a JSON list of past 30 alerts.
        """
        endpoint = f'{self.client.base_url}/APP/Alerts/getHistory'
        resp = await self.client.http_client.get(endpoint)
        validate_resp(resp)
        return parse_resp_as(List[Alert], resp.json())

    async def add_as_fan(self, user_id: int) -> ActionResp:
        """Accept user_id as fan.
        """
        endpoint = f'{self.client.base_url}/APP/Alerts/addAsFan'
        payload = build_params(user_id=user_id)
        resp = await self.client.http_client.post(endpoint, json=payload)
        validate_resp(resp)
        return ActionResp(**resp.json())

    async def add_all_as_fan(self) -> ActionResp:
        """Accept all friendship requests as fans.
        """
        endpoint = f'{self.client.base_url}/APP/Alerts/addAllAsFan'
        resp = await self.client.http_client.post(endpoint)
        validate_resp(resp)
        return ActionResp(**resp.json())

    async def add_as_friend(self, user_id: int) -> ActionResp:
        """Accept user_id as friend.
        """
        endpoint = f'{self.client.base_url}/APP/Alerts/addAsFriend'
        payload = build_params(user_id=user_id)
        resp = await self.client.http_client.post(endpoint, json=payload)
        validate_resp(resp)
        return ActionResp(**resp.json())

    async def add_all_as_friends(self) -> ActionResp:
        """Accept all friendship requests as friends.
        """
        endpoint = f'{self.client.base_url}/APP/Alerts/addAllAsFriends'
        resp = await self.client.http_client.post(endpoint)
        validate_resp(resp)
        return ActionResp(**resp.json())

    async def deny_friendship(self, user_id: int) -> ActionResp:
        """Accept user_id as friend.
        """
        endpoint = f'{self.client.base_url}/APP/Alerts/denyFriendship'
        payload = build_params(user_id=user_id)
        resp = await self.client.http_client.post(endpoint, json=payload)
        validate_resp(resp)
        return ActionResp(**resp.json())

    async def remove_notification(self, user_id: int) -> ActionResp:
        """Accept user_id as friend.
        """
        endpoint = f'{self.client.base_url}/APP/Alerts/removeNotification'
        payload = build_params(user_id=user_id)
        resp = await self.client.http_client.post(endpoint, json=payload)
        validate_resp(resp)
        return ActionResp(**resp.json())
