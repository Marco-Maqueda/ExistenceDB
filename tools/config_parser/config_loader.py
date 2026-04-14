"""
config_loader.py — Loads the config file if file type is supported
into a python dictionary.
"""

import json
import tomllib
from pathlib import Path
# Not implemented on version 0.1.0
# import yaml
# import configparser
# import xmltodict

SUPPORTED_EXTENSIONS = {
    '.json': lambda c: json.loads(c),
#    '.yaml': lambda c: yaml.safe_load(c),
#    '.yml':  lambda c: yaml.safe_load(c),
    '.toml': lambda c: tomllib.loads(c),
#    '.xml':  lambda c: xmltodict.parse(c),
#    '.ini':  lambda c: {s: dict(cp.items(s)) for cp in [configparser.ConfigParser()] for _ in [cp.read_string(c)] for s in cp.sections()}
}

def fetch_config_path(directory: str) -> Path:
    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise NotADirectoryError(f"Directory {directory} not found.")

    config_files = [f for f in dir_path.iterdir() if f.stem == 'config' and f.is_file()]

    if not config_files:
        raise FileNotFoundError(f"No 'config' file found in {directory}")
    if len(config_files) > 1:
        raise RuntimeError(f"Ambiguous config: { [f.name for f in config_files] }")

    path = config_files[0]
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported extension: {path.suffix}")
    return path

def load(directory: str) -> dict[str, object]:
    path = fetch_config_path(directory)
    loader = SUPPORTED_EXTENSIONS[path.suffix.lower()]
    
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    return loader(content)