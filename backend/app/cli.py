import argparse

from app.store import Store, scenario, training
from engine.world import State


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["simulate", "init-dev"])
    parser.add_argument("--scenario", choices=["p0","p1"], default="p0")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--ticks", type=int, default=600)
    args = parser.parse_args()
    if args.command == "init-dev":
        state = Store().load()
    else:
        state = training(args.seed, True) if args.scenario == "p1" else State.create(scenario(), args.seed)
        state.advance(args.ticks)
    print(state.tick, state.digest())


if __name__ == "__main__":
    main()
