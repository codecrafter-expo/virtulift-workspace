"""Register John Malek's own TikTok app with Composio and mint a connect link.

Composio's SHARED TikTok app is broken -- TikTok rejects it at the OAuth step with
a `client_key` error before any login is considered (reproduced 3x). The only fix is
a custom auth config built from your own TikTok developer app.

WHY THIS SCRIPT EXISTS: the MCP tool available in-session can only add/list/remove
connections against Composio's managed app. It has no parameter for supplying custom
credentials. That requires the SDK, which needs an API key. Hence this.

--------------------------------------------------------------------------------
BEFORE RUNNING -- three prerequisites, in order of how likely they are to bite:

1. TIKTOK APP MUST HAVE `video.publish` APPROVED.
   Check at developers.tiktok.com -> your app -> Products.
   Until TikTok audits and approves that scope, the Content Posting API only
   accepts privacy_level=SELF_ONLY -- every post lands PRIVATE, visible to nobody.
   VERIFY THIS FIRST. If it is not approved, nothing downstream matters and you
   should keep posting manually.

2. COMPOSIO'S CALLBACK URL MUST BE WHITELISTED IN YOUR TIKTOK APP.
   Add Composio's redirect URI to the app's "Redirect URI" list, or the OAuth
   round-trip fails the same way it did with the shared app. Composio shows the
   exact URI on the auth-config screen in the dashboard.

3. CREDENTIALS IN A FILE -- never pasted into a chat prompt, which is written
   permanently to session history. Create `pipeline/.tiktok.env` (gitignored):

       COMPOSIO_API_KEY=...        # dashboard.composio.dev -> Settings -> API Keys
       TIKTOK_CLIENT_KEY=awwooxpocwu8ariy
       TIKTOK_CLIENT_SECRET=...    # developers.tiktok.com -> your app

--------------------------------------------------------------------------------
RUN:
    C:\\Users\\keita\\composio-sdk-venv\\Scripts\\python.exe setup_tiktok_composio.py

Prints a connect link. Open it, authorise as the John Malek account, done.
"""
import json, os, sys

ENV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.tiktok.env')
SCOPES = 'user.info.basic,video.publish,video.upload'


def load_env():
    if not os.path.exists(ENV_FILE):
        sys.exit('Missing %s -- see the docstring at the top of this file.' % ENV_FILE)
    env = {}
    with open(ENV_FILE, encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            k, v = line.split('=', 1)
            env[k.strip()] = v.strip().strip('"').strip("'")

    missing = [k for k in ('COMPOSIO_API_KEY', 'TIKTOK_CLIENT_KEY',
                           'TIKTOK_CLIENT_SECRET') if not env.get(k)]
    if missing:
        sys.exit('Missing in .tiktok.env: ' + ', '.join(missing))
    return env


def main():
    env = load_env()
    try:
        from composio import Composio
    except ImportError:
        sys.exit('Run this with the venv interpreter:\n'
                 r'  C:\Users\keita\composio-sdk-venv\Scripts\python.exe '
                 + os.path.basename(__file__))

    client = Composio(api_key=env['COMPOSIO_API_KEY'])

    # TikTok calls them client_key/client_secret; OAuth2 generically calls them
    # client_id/client_secret. Composio expects the generic names, so map them.
    print('Creating custom auth config for toolkit=tiktok ...')
    try:
        cfg = client.auth_configs.create(
            toolkit='tiktok',
            options={
                'type': 'use_custom_auth',
                'auth_scheme': 'OAUTH2',
                'credentials': {
                    'client_id': env['TIKTOK_CLIENT_KEY'],
                    'client_secret': env['TIKTOK_CLIENT_SECRET'],
                    'scopes': SCOPES,
                },
            },
        )
    except Exception as e:
        print('\nauth_configs.create failed: %s: %s' % (type(e).__name__, e))
        print('If it complains about the credentials shape, print the expected '
              'schema with:\n  python -c "from composio.client.types import '
              'auth_config_create_params as p; print(p.__all__)"')
        raise SystemExit(1)

    cfg_id = getattr(cfg, 'id', None) or getattr(cfg, 'nanoid', None)
    print('auth config created:', cfg_id)

    print('Initiating connected account ...')
    conn = client.connected_accounts.initiate(
        user_id='johnmalek', auth_config_id=cfg_id)

    url = getattr(conn, 'redirect_url', None) or getattr(conn, 'redirectUrl', None)
    print('\n' + '=' * 62)
    print('OPEN THIS AND AUTHORISE AS THE JOHN MALEK ACCOUNT:')
    print(url or json.dumps(conn, default=str, indent=1))
    print('=' * 62)
    print('\nThen tell Claude the connection is active. Before posting anything '
          'publicly, it will call TikTok creator_info to confirm the account '
          'actually permits PUBLIC_TO_EVERYONE -- if the app is unaudited it will '
          'only allow SELF_ONLY, and posting would be pointless.')


if __name__ == '__main__':
    main()
