import asyncio
import logging
from typing import AsyncIterator, Optional, Union

from plurk.async_apis.base import BaseApi
from plurk.models import ChannelResp, NewPlurk, NewResponse

logger = logging.getLogger(__name__)

MAX_RETRY_DELAY = 60


class Helper(BaseApi):
    """The class represents the collection of helper methods build on
    existing Plurk APIs. It does not represent an API endpoint directly.
    """

    async def subscribe_to_user_channel(self, max_retries: Optional[int] = None) -> AsyncIterator[ChannelResp]:
        """Returns a generator that yields plurks posted to the user channel.

        The method uses the `/APP/Realtime/getUserChannel` endpoint to get the current users channel
        and yield received results.

        The generator will yield results indefinitely in a `while True:` loop. A failed request is
        logged and retried after 1, 2, 4... up to 60 seconds.

        Args:
            max_retries: how many times in a row to retry before raising the error. Default: retry forever.
        """
        user_channel = await self.client.realtime.get_user_channel()
        new_offset = None
        failures = 0
        while True:
            try:
                channel_resp = await self.client.realtime.get_channel_response(
                    user_channel.comet_server, new_offset=new_offset
                )
            except Exception as e:
                failures += 1
                logger.error('Error occurred: %r', e)
                if max_retries is not None and failures > max_retries:
                    raise
                await asyncio.sleep(min(2 ** min(failures - 1, 10), MAX_RETRY_DELAY))
                continue
            failures = 0
            new_offset = channel_resp.new_offset
            if isinstance(channel_resp, ChannelResp):
                yield channel_resp

    async def iter_updates(self, max_retries: Optional[int] = None) -> AsyncIterator[Union[NewPlurk, NewResponse]]:
        """Yield every new plurk and new response, one at a time.

        Same as `subscribe_to_user_channel`, without having to loop over the `data` of each channel response.
        """
        async for channel_resp in self.subscribe_to_user_channel(max_retries=max_retries):
            for entry in channel_resp.data:
                yield entry
