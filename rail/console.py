import argparse
import json

from .station import Station
from .workflow import review_delivery


def main():
    parser = argparse.ArgumentParser(description='Review an RVB1 device delivery')
    parser.add_argument('frame', type=argparse.FileType('rb'))
    parser.add_argument('pages', type=int)
    parser.add_argument('--threshold', type=int, default=24000)
    args = parser.parse_args()
    with args.frame:
        result = review_delivery(Station(), args.frame, args.pages, args.threshold, 49151)
    print(json.dumps(result, sort_keys=True))
    return 0 if result['state'] == 'accepted' else 1


if __name__ == '__main__':
    raise SystemExit(main())
