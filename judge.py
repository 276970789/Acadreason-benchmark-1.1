import argparse
from utils.process_judge import process_judge


def main():
    parser = argparse.ArgumentParser(
        prog="judge.py",
        description=
        ("Run judging for a configured experiment in config.yaml. "
         "When the experiment's input_data is a folder name, all .jsonl files under results/infer/<folder>/ will be judged."
         ),
    )
    parser.add_argument(
        "-e",
        "--experiment",
        default="judge_test",
        help=
        "Experiment name under 'experiments' in config.yaml (default: judge_test)",
    )
    parser.add_argument(
        "--resume",
        choices=["true", "false"],
        default="true",
        help="Whether to resume from existing outputs: true/false (default: true)",
    )

    args = parser.parse_args()
    resume = (args.resume == "true")
    process_judge(args.experiment, resume=resume)


if __name__ == "__main__":
    main()
