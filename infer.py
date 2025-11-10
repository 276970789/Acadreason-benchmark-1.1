import argparse
from utils.process_infer import process_infer


def main():
    parser = argparse.ArgumentParser(
        prog="infer.py",
        description="Run inference for a configured experiment in config.yaml",
    )
    parser.add_argument(
        "-e",
        "--experiment",
        default="infer_test",
        help=
        "Experiment name under 'experiments' in config.yaml (default: infer_test)",
    )
    # 默认开启 resume
    parser.add_argument(
        "--resume",
        choices=["true", "false"],
        default="true",
        help="Whether to resume from existing outputs: true/false (default: true)",
    )

    args = parser.parse_args()
    resume = (args.resume == "true")
    process_infer(args.experiment, resume=resume)


if __name__ == "__main__":
    main()
