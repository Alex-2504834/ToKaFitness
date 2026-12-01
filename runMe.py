import sys
import shutil
import subprocess
import re
from pathlib import Path


UV_NAME = "uv"
SYNC_COMMAND = "sync"
RUN_COMMAND = "run"
DEV_FILE = "dev.py"
SRC_FOLDER = "src"
EXAMPLE_ENV_FILE = ".example.env"
ENV_FILE = ".env"
JWT_KEY = "JWT_SECRET_KEY"
JWT_PATTERN = rf"^{JWT_KEY}=.*$"


def main():
    currentFolder = Path.cwd()
    print(f"Working directory: {currentFolder}")

    uvPath = shutil.which(UV_NAME)

    if uvPath is None:
        print("Installing UV...")

        subprocess.run([sys.executable, "-m", "pip", "install", UV_NAME], check=True)

        uvCommand = [sys.executable, "-m", UV_NAME]
    else:
        print("UV is already installed.")
        uvCommand = [uvPath]

    print("Syncing dependencies...")

    subprocess.run(uvCommand + [SYNC_COMMAND], cwd=currentFolder, check=True)

    print("Generating JWT secret key...")

    result = subprocess.run(uvCommand + [RUN_COMMAND, DEV_FILE], cwd=currentFolder, capture_output=True, text=True, check=True)

    jwtSecret = result.stdout.strip()
    jwtPrefix = f"{JWT_KEY}="

    if jwtSecret.startswith(jwtPrefix):
        jwtSecret = jwtSecret.removeprefix(jwtPrefix).strip()

    if not jwtSecret or len(jwtSecret.splitlines()) != 1:
        raise ValueError("Invalid JWT secret generated.")

    srcFolder = currentFolder / SRC_FOLDER
    exampleEnv = srcFolder / EXAMPLE_ENV_FILE
    envFile = srcFolder / ENV_FILE

    if not exampleEnv.is_file():
        raise FileNotFoundError(f"{exampleEnv} was not found.")

    print("Creating .env file...")

    envContent = exampleEnv.read_text(encoding="utf-8")

    envContent, replacementCount = re.subn(JWT_PATTERN, lambda _: f"{JWT_KEY}={jwtSecret}", envContent, flags=re.MULTILINE)

    if not replacementCount:
        raise ValueError(f"{JWT_KEY} not found in {exampleEnv}.")

    envFile.write_text(envContent, encoding="utf-8")

    print("JWT secret key configured successfully.")
    print("Setup complete!")
    print("Press F5")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Setup failed: {error}")
        sys.exit(1)