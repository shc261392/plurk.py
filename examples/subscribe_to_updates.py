""" Subscribe to updates example

Prerequisites:
- Create a Plurk app at https://www.plurk.com/PlurkApp/create
- Obtain an access token and token secret for your bot user.
- Create a .env file with PLURK_APP_KEY, PLURK_APP_SECRET, PLURK_TOKEN and PLURK_TOKEN_SECRET.

What this example script does:
1.  Loads credentials from the .env file.
2.  Performs OAuth with pre-fetched tokens.
3.  Uses the helper function to run indefinitely and print all received updates.
"""

from plurk import Client
from plurk.models import NewPlurk, NewResponse

with Client.from_env('.env') as client:
    print('Subscribed to timeline updates...')
    for entry in client.helpers.iter_updates():
        if isinstance(entry, NewPlurk):
            print(f'New plurk detected. plurk_id: {entry.plurk_id}, content_raw: {entry.content_raw}')
        elif isinstance(entry, NewResponse):
            print(f'New response detected. plurk_id: {entry.plurk_id}')
