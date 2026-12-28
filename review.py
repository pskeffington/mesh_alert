"""Offline advisory review. All decisions apply only to this user's local ledger."""
import argparse
from contextlib import closing
import os
import sqlite3
import sys

from review_store import ReviewError, connect, decide, ingest, read_saved, records
from review_view import TEXT, render


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ReviewError('usage')


def arguments(argv):
    root = Parser(description=__doc__, allow_abbrev=False)
    root.add_argument('--lang', choices=TEXT, default='en')
    commands = root.add_subparsers(required=True, dest='command', parser_class=Parser)
    commands.add_parser('import', help='import one saved JSONL file').add_argument('file')
    for name in ('list', 'show', 'acknowledge', 'dismiss'):
        command = commands.add_parser(name, allow_abbrev=False)
        if name != 'list':
            command.add_argument('id')
        if name in ('list', 'show'):
            command.add_argument('--html', action='store_true')
        if name == 'list':
            command.add_argument('--page', type=int, default=1)
            command.add_argument('--state', choices=('pending', 'acknowledged', 'dismissed',
                                                     'unavailable', 'expired'))
    return root.parse_args(argv)


def run(args):
    if args.command == 'import':
        try:
            batch = read_saved(args.file)
        except OSError:
            raise ReviewError('invalid') from None
        with closing(connect()) as db:
            inserted = ingest(db, batch)
        return f"{TEXT[args.lang]['imported']} {inserted}"
    key = getattr(args, 'id', None)
    with closing(connect()) as db:
        if args.command in ('acknowledge', 'dismiss'):
            decide(db, key, 'acknowledged' if args.command == 'acknowledge' else 'dismissed')
        page = getattr(args, 'page', 1)
        if not 1 <= page <= 10**12:
            raise ReviewError('usage')
        state = getattr(args, 'state', None)
        rows = records(db, key, state, page)
    more = None
    if len(rows) > 50:
        more = f'python review.py --lang {args.lang} list --page {page + 1}'
        if state:
            more += f' --state {state}'
        if args.html:
            more += ' --html'
    return render(rows[:50], args.lang, html=getattr(args, 'html', False), more=more)


def main(argv):
    lang = 'en'
    if len(argv) >= 2 and argv[0] == '--lang' and argv[1] in TEXT:
        lang = argv[1]
    try:
        args = arguments(argv)
        lang = args.lang
        output = run(args)
        sys.stdout.buffer.write((output.rstrip() + '\n').encode('utf-8'))
        return 0
    except ReviewError as error:
        key = error.args[0]
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, OverflowError):
        key = 'storage'
    sys.stderr.buffer.write((TEXT[lang][key] + '\n').encode('utf-8'))
    return 2 if key in ('invalid', 'usage') else 1


if __name__ == '__main__':
    os.umask(0o077)
    raise SystemExit(main(sys.argv[1:]))
