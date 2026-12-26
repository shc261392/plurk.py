"""Command line example written for agents: every command prints one JSON document on stdout.

Try it without an account or network:

    python examples/agent_cli.py --offline me
    python examples/agent_cli.py --offline timeline --limit 2

With real credentials (see .env.example):

    python examples/agent_cli.py me
    python examples/agent_cli.py timeline --limit 5 --filter responded
    python examples/agent_cli.py responses 123456
    python examples/agent_cli.py post "Hello" --qualifier says          # dry run, posts nothing
    python examples/agent_cli.py post "Hello" --qualifier says --send   # really posts
    python examples/agent_cli.py reply 123456 "Hi" --send

Exit codes: 0 success, 1 Plurk refused the request, 2 wrong usage or missing credentials.
"""
import argparse
import json
import sys
from urllib.parse import parse_qs

import httpx2

from plurk import Client, Filter, PlurkError, Qualifier


def fake_plurk(request: httpx2.Request) -> httpx2.Response:
    """Stands in for www.plurk.com in --offline mode. The same trick works in your own tests.
    """
    user = {
        'id': 1, 'nick_name': 'demo', 'display_name': 'Demo', 'full_name': 'Demo User', 'status': 'user',
        'has_profile_image': 0, 'timeline_privacy': 0, 'gender': 2, 'karma': 99.5, 'premium': False,
        'verified_account': False, 'dateformat': 0, 'default_lang': 'en', 'friend_list_privacy': 'public',
        'location': '', 'bday_privacy': 0, 'background_id': 0, 'show_ads': False, 'plurks_count': 3,
        'response_count': 0, 'profile_views': 0, 'avatar_small': '', 'avatar_medium': '', 'avatar_big': '',
        'about': '', 'about_renderred': '', 'page_title': '', 'recruited': 0, 'relationship': 'not_saying',
        'friends_count': 0, 'fans_count': 0, 'join_date': 'Thu, 01 Jan 2026 00:00:00 GMT', 'privacy': 'world',
        'accept_private_plurk_from': 'all', 'post_anonymous_plurk': False, 'badges': [],
        'setup_twitter_sync': False, 'filter': {'porn': 0, 'anonymous': 0}, 'anniversary': {},
        'creature': 0, 'creature_special': 0,
    }

    def plurk(plurk_id, content):
        return {
            'plurk_id': plurk_id, 'content': content, 'content_raw': content, 'qualifier': 'says',
            'posted': f'Thu, 01 Jan 2026 00:0{plurk_id}:00 GMT', 'user_id': 1, 'owner_id': 1, 'lang': 'en',
            'response_count': 1, 'responses_seen': 0, 'is_unread': 0, 'no_comments': 0, 'replurked': False,
            'replurkers': [], 'replurkers_count': 0, 'favorers': [], 'favorite': False, 'favorite_count': 0,
            'anonymous': False, 'plurk_type': 0, 'coins': 0, 'porn': False, 'publish_to_followers': True,
            'with_poll': False, 'has_gift': False, 'responded': 0, 'mentioned': 0,
        }

    def response(content):
        return {
            'id': 9, 'plurk_id': 1, 'user_id': 1, 'content': content, 'content_raw': content, 'editability': 0,
            'lang': 'en', 'posted': 'Thu, 01 Jan 2026 00:05:00 GMT', 'qualifier': 'says',
        }

    params = {k: v[0] for k, v in parse_qs(request.url.query.decode()).items()}
    body = json.loads(request.content) if request.content else {}
    path = request.url.path
    if path == '/APP/Users/me':
        data = user
    elif path == '/APP/Timeline/getPlurks':
        plurks = [plurk(3, 'Third'), plurk(2, 'Second'), plurk(1, 'First')]
        data = {'plurks': plurks[:int(params['limit'])], 'plurk_users': {'1': user}}
    elif path == '/APP/Responses/get':
        data = {'friends': {'1': user}, 'response_count': 1, 'responses_seen': 0, 'responses': [response('Hi')]}
    elif path == '/APP/Timeline/plurkAdd':
        data = plurk(4, body['content'])
    elif path == '/APP/Responses/responseAdd':
        data = response(body['content'])
    else:
        return httpx2.Response(404, json={'error_text': f'{path} is not available offline'})
    return httpx2.Response(200, json=data)


def summarize(item):
    """Keep the fields that matter for a plurk or a response
    """
    fields = ('plurk_id', 'id', 'user_id', 'qualifier', 'content_raw', 'posted', 'response_count')
    data = item.dict_original()
    return {k: data[k] for k in fields if data.get(k) is not None}


def run(client: Client, args: argparse.Namespace):
    if args.command == 'me':
        me = client.users.me()
        return {'id': me.id, 'nick_name': me.nick_name, 'karma': me.karma, 'plurks_count': me.plurks_count}
    if args.command == 'timeline':
        resp = client.timeline.get_plurks(limit=args.limit, offset=args.offset, filter=args.filter)
        return [summarize(plurk) for plurk in resp.plurks]
    if args.command == 'responses':
        return [summarize(response) for response in client.responses.get(args.plurk_id).responses]
    if not args.send:
        return {'dry_run': True, 'command': args.command, 'content': args.content, 'qualifier': args.qualifier}
    if args.command == 'post':
        return summarize(client.timeline.plurk_add(args.content, qualifier=args.qualifier))
    return summarize(client.responses.response_add(args.plurk_id, args.content, qualifier=args.qualifier))


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--offline', action='store_true', help='use fake data, no account or network needed')
    parser.add_argument('--env-file', default='.env', help='default: .env')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('me', help='who am I')
    timeline = commands.add_parser('timeline', help='latest plurks')
    timeline.add_argument('--limit', type=int, default=10)
    timeline.add_argument('--offset', help='only plurks older than this GMT time, YYYY-mm-ddTHH:MM:SS')
    timeline.add_argument('--filter', choices=[f.value for f in Filter])
    commands.add_parser('responses', help='responses of a plurk').add_argument('plurk_id', type=int)
    post = commands.add_parser('post', help='add a plurk')
    reply = commands.add_parser('reply', help='respond to a plurk')
    reply.add_argument('plurk_id', type=int)
    for command in (post, reply):
        command.add_argument('content')
        command.add_argument('--qualifier', default='', choices=[q.value for q in Qualifier])
        command.add_argument('--send', action='store_true', help='really send it; without this it is a dry run')
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.offline:
        options = {'transport': httpx2.MockTransport(fake_plurk)}
        client = Client('key', 'secret', token='token', token_secret='secret', http_options=options)
    else:
        try:
            client = Client.from_env(args.env_file)
        except ValueError as exc:
            print(exc, file=sys.stderr)
            return 2
        if not client.token:
            print('PLURK_TOKEN and PLURK_TOKEN_SECRET must be set', file=sys.stderr)
            return 2
    with client:
        try:
            result = run(client, args)
        except PlurkError as exc:
            print(f'{type(exc).__name__} (HTTP {exc.status_code}): {exc}', file=sys.stderr)
            return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
