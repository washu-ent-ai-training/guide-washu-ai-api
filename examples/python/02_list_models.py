"""Example 2 - List available models (discovery endpoint).

What it does
    Calls the discovery endpoint, which returns the gateway's live configuration,
    including the models it offers. Model IDs at WashU can differ from the
    provider's own names, so always copy IDs from here or from the portal.

Good to know
    Your app can call only the models its API roles allow. Calling another model
    returns 403 Forbidden. The portal's Browse Models / Test Discovery page
    (https://askwashu-api.wustl.edu/TestDiscovery) shows which models your app can use.
    To request more models, contact the IT Help Desk.

Run it
    python 02_list_models.py
"""
from washu_ai import WashUAI

config = WashUAI().discovery()
print(f"Gateway: {config.get('provider', '')}\n")
print(f"{'MODEL ID':32} {'FORMAT':10} {'YOUR APP CAN USE IT'}")
for m in config.get("models", []):
    access = "yes" if m.get("app_has_access") else "no (403)"
    print(f"{m.get('id', ''):32} {m.get('api_format', ''):10} {access}")
