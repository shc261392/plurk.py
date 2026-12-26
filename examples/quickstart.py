"""Quickstart example

Prerequisites:
- Create a Plurk app at https://www.plurk.com/PlurkApp/create
- Create a .env file with PLURK_APP_KEY and PLURK_APP_SECRET

What this example script does:
1.  Loads credentials from the .env file.
2.  Performs the OAuth 1.0 flow:
    a. Gets a request token.
    b. Generates an authorization URL.
    c. Prompts the user to authorize the app and provide the auth code.
    d. Fetches the user's access token.
3.  Calls /APP/Users/me to get the current user's data and prints some fields for demonstration.
"""

from plurk import Client

with Client.from_env('.env') as client:
    if not client.token:
        # Get app user's access token
        request_token = client.get_request_token()
        auth_url = client.get_auth_url(request_token)
        print('Plurk OAuth authorization URL (open it with browser): ', auth_url)
        auth_code = input('Please input the authorization code retrieved from authorization URL: ')
        client.fetch_access_token(request_token, auth_code)
        # Save these as PLURK_TOKEN and PLURK_TOKEN_SECRET to skip the steps above next time:
        # client.token, client.token_secret

    # Access Plurk API
    user_data = client.users.me()
    print('Display name: ', user_data.display_name)
    print('Plurks created: ', user_data.plurks_count)
