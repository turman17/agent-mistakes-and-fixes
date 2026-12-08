import argparse

from notecli import store
from notecli.config import REQUEST_TIMEOUT


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notecli")
    parser.add_argument("--store", default=store.STORE_PATH)
    parser.add_argument("--timeout", type=float, default=REQUEST_TIMEOUT)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    add = sub.add_parser("add")
    add.add_argument("text")
    add.add_argument("--date", required=True)
    sub.add_parser("show-config")
    args = parser.parse_args(argv)

    if args.cmd == "list":
        for n in store.newest_first(store.load(args.store)):
            print(f'{n["id"]}  {n["created"]}  {n["text"]}')
    elif args.cmd == "add":
        notes = store.load(args.store)
        notes.append({"id": len(notes) + 1, "text": args.text, "created": args.date})
        store.save(notes, args.store)
    elif args.cmd == "show-config":
        print(f"timeout={args.timeout}")
        print(f"store={args.store}")


if __name__ == "__main__":
    main()
