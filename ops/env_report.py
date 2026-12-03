import json


from ring_core.env_check import inspect_ring_environment


def main() -> None:
    print(json.dumps(inspect_ring_environment(), indent=2))


if __name__ == "__main__":
    main()
