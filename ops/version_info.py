import json


from ring_core.release_info import release_metadata


def main() -> None:
    print(json.dumps(release_metadata(), indent=2))


if __name__ == "__main__":
    main()
