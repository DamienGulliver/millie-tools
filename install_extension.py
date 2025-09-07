# install_extension.py
import shutil
import os
from pathlib import Path

def install_extension():
    # Find PyRevit extensions folder
    pyrevit_path = Path.home() / "AppData" / "Roaming" / "pyRevit" / "Extensions"
    
    # Copy your extension
    source = Path("millie_tools.extension")
    destination = pyrevit_path / "millie_tools.extension"
    
    if destination.exists():
        shutil.rmtree(destination)
    
    shutil.copytree(source, destination)
    print(f"Extension installed to {destination}")

if __name__ == "__main__":
    install_extension()