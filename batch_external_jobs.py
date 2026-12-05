import argparse
import traceback
from pathlib import Path

from resume_optimizer.cli import add_job, generate_all
from resume_optimizer.cli.common import load_job

def build_parser() -> argparse.ArgumentParser:
  # Reuse the real subcommand parsers so every flag gets its CLI default
  parser = argparse.ArgumentParser(prog="resume_optimizer")
  subparsers = parser.add_subparsers(dest="command", required=True)
  add_job.register(subparsers)
  generate_all.register(subparsers)
  return parser

def add_jobs(parser: argparse.ArgumentParser, directory: Path) -> list[int]:
  files = sorted(directory.glob("*.txt"))
  print(f"Found {len(files)} job files in {directory}")

  job_ids = []
  for index, file_path in enumerate(files, start = 1):
    print(f"\n===== add_job [{index}/{len(files)}] {file_path.name} =====")

    try:
      args = parser.parse_args(["add_job", "--file-path", str(file_path)])
      job = load_job(None, args.file_path, args.scraper_job_id)
      print(f"Job stored as job id {job.id}: {job.title} at {job.company_name}")
      job_ids.append(job.id)
    except Exception:
      print(f"Failed to add {file_path}")
      traceback.print_exc()

  return job_ids

def generate(parser: argparse.ArgumentParser, job_ids: list[int], extra_args: list[str]) -> None:
  for index, job_id in enumerate(job_ids, start = 1):
    print(f"\n===== generate_all [{index}/{len(job_ids)}] job id {job_id} =====")

    try:
      args = parser.parse_args(["generate_all", "--job-id", str(job_id), *extra_args])
      args.handler(args)
    except Exception:
      print(f"Failed for job id {job_id}")
      traceback.print_exc()

def main() -> None:
  parser = argparse.ArgumentParser(description="Add every job file in a directory, then run generate_all on them")
  parser.add_argument("--directory", type = Path, default = Path("data/external_jobs/Ramp"))
  parser.add_argument("--start-id", type = int, default = 23, help = "Only generate for job ids >= this")
  parser.add_argument("--restricted-skills", action = "store_true", help = "Drop --unrestricted-skills")
  args, extra_args = parser.parse_known_args()

  cli_parser = build_parser()
  job_ids = add_jobs(cli_parser, args.directory)

  to_generate = sorted({job_id for job_id in job_ids if job_id >= args.start_id})
  print(f"\nGenerating for {len(to_generate)} job ids: {to_generate}")

  if not args.restricted_skills:
    extra_args = ["--unrestricted-skills", *extra_args]

  generate(cli_parser, to_generate, extra_args)

if __name__ == "__main__":
  main()
