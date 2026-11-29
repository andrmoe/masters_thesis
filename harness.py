import subprocess
from typing import Generator
from pathlib import Path
from time import sleep
import requests
import csv


def prep_repair(name: str, pdf_url: str, git_url: str, base_path: Path) -> None:
    print(f'Cloning repo for {name}')
    subprocess.run(['git', 'clone', '--depth', '1', git_url, base_path / name], check=True)
    print(f'Downloading pdf for {name}')
    pdf_response = requests.get(pdf_url)
    pdf_response.raise_for_status()
    with open(base_path / name / f'{name}.pdf', 'wb') as f:
        f.write(pdf_response.content)
    
    
def get_repair_tasks(csv_file: Path) -> Generator[tuple[str, str], None, None]:
    with open(csv_file, 'r', newline='') as f:
        for row in csv.reader(f):
            yield row[0], row[1]

def main() -> int:
    for pdf_url, git_url in get_repair_tasks(Path(__file__).parent / 'repro_targets.csv'):
        name = git_url.split('/')[-1].replace('.git', '')
        prep_repair(name, pdf_url, git_url, Path.home() / 'paper_repair')
        sleep(2)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
    