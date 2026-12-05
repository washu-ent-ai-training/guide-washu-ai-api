"""Example 1 - Check your setup (get an access token).

What it does
    Uses your client ID and client secret to request an OAuth 2.0 access token.
    If this works, your credentials and network access are set up correctly.
    It prints the token's length only, never the token itself.

Before you run it
    1. Create an app in the WashU AI API portal: https://askwashu-api.wustl.edu/
       (log in with your WashU Key, then Create APIM Account). Copy the client secret when it's shown;
       it's displayed only once.
    2. Copy ../../.env.example to ../../.env and fill in your values.
       The portal's Test Config page shows your token URL and scope.
    3. Be on the WashU network or VPN (the API isn't reachable from the internet).

Run it
    pip install -r requirements.txt
    python 01_check_setup.py

If it fails
    401/400 from the token URL: check your client ID, secret, and scope.
    Connection errors: connect to the WashU VPN.
"""
from washu_ai import WashUAI

client = WashUAI()
token = client.token()
print(f"Got a token ({len(token)} characters). Your credentials work.")
