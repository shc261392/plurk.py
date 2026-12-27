"""Bot basic example

Most of the time, a Plurk bot app will be used together with a Plurk user
created for the app. That means the user who runs the script (the app owner)
also has full control over the user who allow the app to authenticate via OAuth.

In other words, in the most common scenario for a Plurk bot, the OAuth access token
can be obtained in advance (by using the client, or by Purk test console
https://www.plurk.com/OAuth/test)

The script is an example for using the plurk.py if you already have the bot
user's access token.

Prerequisites:
- Create a Plurk app at https://www.plurk.com/PlurkApp/create
- Obtain an access token and token secret for your bot user.
- Create a .env file with PLURK_APP_KEY, PLURK_APP_SECRET, PLURK_TOKEN and PLURK_TOKEN_SECRET.
"""

from plurk import Client

with Client.from_env('.env') as client:
    # Access Plurk API
    user_data = client.users.me()
    print('Display name: ', user_data.display_name)
    print('Plurks created: ', user_data.plurks_count)
