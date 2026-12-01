import subprocess
from typing import Generator
from pathlib import Path
from time import sleep
import requests
import csv


def get_prompt(name: str) -> str:
    return f"""Your task is to fully reproduce all the experiments in the included paper, using the code in this git repository. 
    Create a new branch named 'repro' with a docker file and the necessary code changes. 
    An automated process on another machine will clone this branch, 
    and run 'docker build -t {name} . && docker -d --name {name}-container run {name}. 
    The raw results from the experiments must end up in a mounted volume named 'results'."""


def prep_repair(name: str, pdf_url: str, git_url: str, base_path: Path) -> None:
    print(f'Cloning repo for {name}')
    subprocess.run(['git', 'clone', '--depth', '1', git_url, base_path / name], check=True)
    print(f'Downloading pdf for {name}')
    pdf_response = requests.get(pdf_url)
    pdf_response.raise_for_status()
    with open(base_path / name / f'{name}.pdf', 'wb') as f:
        f.write(pdf_response.content)


def start_agent(name: str, base_path: Path) -> None:
    subprocess.run(['claude', get_prompt(name)], check=True, cwd=base_path / name)

    
def get_repair_tasks(csv_file: Path) -> Generator[tuple[str, str], None, None]:
    with open(csv_file, 'r', newline='') as f:
        for row in csv.reader(f):
            yield row[0], row[1]

def main() -> int:
    base_path = Path.home() / 'paper_repair'
    for pdf_url, git_url in get_repair_tasks(Path(__file__).parent / 'repro_targets.csv'):
        name = git_url.split('/')[-1].replace('.git', '')
        prep_repair(name, pdf_url, git_url, base_path)
        start_agent(name, base_path)
        sleep(2)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
    