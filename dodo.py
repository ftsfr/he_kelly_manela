import os
import platform
import sys
from pathlib import Path

import chartbook
from doit.tools import run_once

sys.path.insert(1, "./src/")

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"
OUTPUT_DIR = BASE_DIR / "_output"
DATAFRAME_DOCS = sorted(Path("docs_src/dataframes").glob("*.md"))
OS_TYPE = "nix" if platform.system() != "Windows" else "windows"

# A download that fails stops only the tasks that need it.
DOIT_CONFIG = {"continue": True}


## Helpers for handling Jupyter Notebook tasks
os.environ["PYDEVD_DISABLE_FILE_VALIDATION"] = "1"


## Helper functions for automatic execution of Jupyter notebooks
# fmt: off
def jupyter_execute_notebook(notebook_path):
    return f"jupyter nbconvert --execute --to notebook --ClearMetadataPreprocessor.enabled=True --inplace {notebook_path}"
def jupyter_to_html(notebook_path, output_dir=OUTPUT_DIR):
    return f"jupyter nbconvert --to html --output-dir={output_dir} {notebook_path}"
def jupyter_to_md(notebook_path, output_dir=OUTPUT_DIR):
    """Requires jupytext"""
    return f"jupytext --to markdown --output-dir={output_dir} {notebook_path}"
def jupyter_to_python(notebook_path, notebook, build_dir):
    """Convert a notebook to a python script"""
    return f"jupyter nbconvert --to python {notebook_path} --output _{notebook}.py --output-dir {build_dir}"
def jupyter_clear_output(notebook_path):
    """Clear the output of a notebook"""
    return f"jupyter nbconvert --ClearOutputPreprocessor.enabled=True --ClearMetadataPreprocessor.enabled=True --inplace {notebook_path}"
# fmt: on


def mv(from_path, to_path):
    """Copy a notebook to a folder"""
    from_path = Path(from_path)
    to_path = Path(to_path)
    to_path.mkdir(parents=True, exist_ok=True)
    if OS_TYPE == "nix":
        command = f"mv {from_path} {to_path}"
    else:
        command = f"move {from_path} {to_path}"
    return command


def copy_dir_contents_to_folder(dir_path, destination_folder):
    """Copy a directory to a folder"""
    dir_path = Path(dir_path)
    destination_folder = Path(destination_folder)
    destination_folder.mkdir(parents=True, exist_ok=True)
    if OS_TYPE == "nix":
        command = f"cp -r {dir_path}/* {destination_folder}"
    else:
        command = f"xcopy /E /I {dir_path}/ {destination_folder}"
    return command


##################################
## Begin rest of PyDoit tasks here
##################################


def task_config():
    """Create empty directories for data and output if they don't exist"""
    def create_dirs():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return {
        "actions": [create_dirs],
        "targets": [DATA_DIR, OUTPUT_DIR],
        # doit cannot fingerprint a folder, so without this the task would run every time.
        "uptodate": [run_once],
        "verbosity": 2,
    }


def task_pull_hkm():
    """Pull the factors and test assets of He, Kelly and Manela from Manela's website (public)."""
    return {
        "actions": [
            f"python ./src/pull_he_kelly_manela.py",
        ],
        "targets": [
            DATA_DIR / "He_Kelly_Manela_Factors_monthly.csv",
            DATA_DIR / "He_Kelly_Manela_Factors_daily.csv",
            DATA_DIR / "He_Kelly_Manela_Factors_And_Test_Assets_monthly.csv",
            DATA_DIR / "He_Kelly_Manela_Factors_And_Test_Assets.csv",
        ],
        "file_dep": [
            f"./src/pull_he_kelly_manela.py",
        ],
        "clean": [],
        "task_dep": ["config"],
    }


def task_format():
    """Format data into standardized FTSFR datasets"""
    return {
        "actions": [
            f"python ./src/create_ftsfr_datasets.py",
        ],
        "targets": [
            DATA_DIR / "ftsfr_he_kelly_manela_factors_monthly.parquet",
            DATA_DIR / "ftsfr_he_kelly_manela_factors_daily.parquet",
            DATA_DIR / "ftsfr_he_kelly_manela_all.parquet",
        ],
        "file_dep": [
            f"./src/create_ftsfr_datasets.py",
            f"./src/pull_he_kelly_manela.py",
            DATA_DIR / "He_Kelly_Manela_Factors_monthly.csv",
            DATA_DIR / "He_Kelly_Manela_Factors_daily.csv",
            DATA_DIR / "He_Kelly_Manela_Factors_And_Test_Assets_monthly.csv",
        ],
        "clean": [],
    }


def task_compare_to_papers():
    """Compute Tables 4 and 5 of the paper from the posted data."""
    return {
        "actions": ["python src/compare_to_papers.py"],
        "file_dep": [
            "src/compare_to_papers.py",
            DATA_DIR / "He_Kelly_Manela_Factors_And_Test_Assets.csv",
        ],
        "targets": [OUTPUT_DIR / "hkm_tables_4_and_5.csv"],
        "verbosity": 2,
    }


def task_test():
    """Check the authors' files, the datasets and the tables."""
    return {
        "actions": ["python -m pytest -q"],
        "file_dep": [
            *sorted(Path("src").glob("*.py")),
            *sorted(Path("tests").glob("*.py")),
            "chartbook.toml",
            "dodo.py",
            *DATAFRAME_DOCS,
            DATA_DIR / "He_Kelly_Manela_Factors_monthly.csv",
            DATA_DIR / "He_Kelly_Manela_Factors_daily.csv",
            DATA_DIR / "He_Kelly_Manela_Factors_And_Test_Assets_monthly.csv",
            DATA_DIR / "He_Kelly_Manela_Factors_And_Test_Assets.csv",
            DATA_DIR / "ftsfr_he_kelly_manela_factors_monthly.parquet",
            DATA_DIR / "ftsfr_he_kelly_manela_factors_daily.parquet",
            DATA_DIR / "ftsfr_he_kelly_manela_all.parquet",
        ],
        "verbosity": 2,
    }


notebook_tasks = {
    "summary_he_kelly_manela_ipynb": {
        "path": "./src/summary_he_kelly_manela_ipynb.py",
        "file_dep": [
            DATA_DIR / "ftsfr_he_kelly_manela_factors_monthly.parquet",
            DATA_DIR / "ftsfr_he_kelly_manela_factors_daily.parquet",
            DATA_DIR / "ftsfr_he_kelly_manela_all.parquet",
        ],
        "targets": [],
    },
}
notebook_files = []
for notebook in notebook_tasks.keys():
    pyfile_path = Path(notebook_tasks[notebook]["path"])
    notebook_files.append(pyfile_path)


# fmt: off
def task_run_notebooks():
    """Preps the notebooks for presentation format.
    Execute notebooks if the script version of it has been changed.
    """

    for notebook in notebook_tasks.keys():
        pyfile_path = Path(notebook_tasks[notebook]["path"])
        notebook_path = pyfile_path.with_suffix(".ipynb")
        yield {
            "name": notebook,
            "actions": [
                f"jupytext --to notebook --output {notebook_path} {pyfile_path}",
                jupyter_execute_notebook(notebook_path),
                jupyter_to_html(notebook_path),
                mv(notebook_path, OUTPUT_DIR),
            ],
            "file_dep": [
                pyfile_path,
                *notebook_tasks[notebook]["file_dep"],
            ],
            "targets": [
                OUTPUT_DIR / f"{notebook}.html",
                *notebook_tasks[notebook]["targets"],
            ],
            "clean": True,
        }
# fmt: on


def task_generate_charts():
    """Generate interactive HTML charts."""
    return {
        "actions": ["python src/generate_chart.py"],
        "file_dep": [
            "src/generate_chart.py",
            DATA_DIR / "ftsfr_he_kelly_manela_factors_monthly.parquet",
        ],
        "targets": [
            OUTPUT_DIR / "hkm_factors_replication.html",
        ],
        "verbosity": 2,
        "task_dep": ["format"],
    }


def task_generate_pipeline_site():
    return {
        "actions": [
            "chartbook docs build -f",
        ],
        "targets": ["docs/index.html"],
        "file_dep": ["chartbook.toml", "docs_src/replication_notes.md", *DATAFRAME_DOCS, OUTPUT_DIR / "hkm_factors_replication.html", *notebook_files],
        "task_dep": ["generate_charts"],
    }
