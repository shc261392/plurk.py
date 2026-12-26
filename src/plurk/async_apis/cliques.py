from typing import List

from plurk.async_apis.base import BaseApi
from plurk.exceptions import validate_resp
from plurk.models import ActionResp, PublicUserData
from plurk.utils import build_params, parse_resp_as


class Cliques(BaseApi):
    async def get_cliques(self) -> List[str]:
        r"""Return a list of clique names.
        """
        endpoint = f'{self.client.base_url}/APP/Cliques/getCliques'
        resp = await self.client.http_client.get(endpoint)
        validate_resp(resp)
        return resp.json()

    async def get_clique(self, clique_name) -> List[PublicUserData]:
        r"""Get users in a clique.
        """
        endpoint = f'{self.client.base_url}/APP/Cliques/getClique'
        params = build_params(clique_name=clique_name)
        resp = await self.client.http_client.get(endpoint, params=params)
        validate_resp(resp)
        return parse_resp_as(List[PublicUserData], resp.json())

    async def create_clique(self, clique_name: str) -> ActionResp:
        r"""Create a new clique.
        """
        endpoint = f'{self.client.base_url}/APP/Cliques/createClique'
        payload = build_params(clique_name=clique_name)
        resp = await self.client.http_client.post(endpoint, json=payload)
        validate_resp(resp)
        return ActionResp(**resp.json())

    async def rename_clique(self, clique_name: str, new_name: str) -> ActionResp:
        r"""Rename a clique.
        """
        endpoint = f'{self.client.base_url}/APP/Cliques/renameClique'
        payload = build_params(clique_name=clique_name, new_name=new_name)
        resp = await self.client.http_client.post(endpoint, json=payload)
        validate_resp(resp)
        return ActionResp(**resp.json())

    async def add(self, clique_name: str, user_id: int) -> ActionResp:
        r"""Add a user to the clique.
        """
        endpoint = f'{self.client.base_url}/APP/Cliques/add'
        payload = build_params(clique_name=clique_name, user_id=user_id)
        resp = await self.client.http_client.post(endpoint, json=payload)
        validate_resp(resp)
        return ActionResp(**resp.json())

    async def remove(self, clique_name: str, user_id: int) -> ActionResp:
        r"""Add a user to the clique.
        """
        endpoint = f'{self.client.base_url}/APP/Cliques/remove'
        payload = build_params(clique_name=clique_name, user_id=user_id)
        resp = await self.client.http_client.post(endpoint, json=payload)
        validate_resp(resp)
        return ActionResp(**resp.json())
