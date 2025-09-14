#!/usr/bin/env python3
# Generated on 2025-09-14 13:02:41

"""
node-js/nodejs_manager.py

A Python module to manage NodeJS versions and execute Node scripts.

This module provides a simple interface to install, use, and manage
multiple NodeJS versions using `nvm` (Node Version Manager). It also includes
functionality to execute Node scripts with a specific NodeJS version.

Requires:
    - `nvm` to be installed on the system (https://github.com/nvm-sh/nvm)
    - Python 3.6 or higher

Example Usage:
    ```python
    from nodejs_manager import NodeJsManager

    manager = NodeJsManager()

    # Install NodeJS version 16
    try:
        manager.install_node("16")
    except Exception as e:
        print(f"Error installing NodeJS: {e}")

    # Use NodeJS version 16 for subsequent commands
    try:
        manager.use_node("16")
    except Exception as e:
        print(f"Error using NodeJS: {e}")

    # Execute a Node script
    try:
        result = manager.execute_script("my_script.js", args=["--verbose", "input.txt"])
        print(f"Script output:\n{result}")
    except Exception as e:
        print(f"Error executing script: {e}")

    # List installed NodeJS versions
    try:
        versions = manager.list_installed_versions()
        print(f"Installed NodeJS versions: {versions}")
    except Exception as e:
        print(f"Error listing versions: {e}")

    # Uninstall NodeJS version 16
    try:
        manager.uninstall_node("16")
    except Exception as e:
        print(f"Error uninstalling NodeJS: {e}")
    ```
"""

import subprocess
import os
import shlex
import logging

# Configure logging (optional, but recommended)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class NodeJsManager:
    """
    Manages NodeJS versions using NVM and executes Node scripts.
    """

    def __init__(self, nvm_path: str = None):
        """
        Initializes the NodeJsManager.

        Args:
            nvm_path:  The path to the nvm script. If None, it attempts to find
                       it from the environment variable `NVM_DIR` or assumes
                       it's in the standard location `$HOME/.nvm/nvm.sh`.
        """
        if nvm_path is None:
            nvm_dir = os.environ.get('NVM_DIR', os.path.join(os.path.expanduser("~"), ".nvm"))
            self.nvm_path = os.path.join(nvm_dir, "nvm.sh")
        else:
            self.nvm_path = nvm_path

        if not os.path.exists(self.nvm_path):
            raise FileNotFoundError(f"NVM script not found at: {self.nvm_path}.  Ensure NVM is installed.")

        self.nvm_source_cmd = f". {shlex.quote(self.nvm_path)} && nvm"  # Properly quote the path

    def _run_command(self, command: str, check: bool = True) -> str:
        """
        Executes a shell command using subprocess.

        Args:
            command: The command to execute.
            check: Whether to raise an exception if the command fails.

        Returns:
            The standard output of the command.

        Raises:
            subprocess.CalledProcessError: If the command fails and check is True.
        """
        try:
            logging.debug(f"Executing command: {command}")
            process = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                check=check  # Raise exception on non-zero exit code
            )
            logging.debug(f"Command completed with return code: {process.returncode}")
            if process.stderr:
                 logging.warning(f"Command stderr: {process.stderr}")  # Log stderr for warnings
            return process.stdout.strip()
        except subprocess.CalledProcessError as e:
            logging.error(f"Command failed: {e.stderr}")
            raise

    def install_node(self, version: str) -> None:
        """
        Installs a specific NodeJS version using NVM.

        Args:
            version: The NodeJS version to install (e.g., "16", "18.1.0", "lts/*").

        Raises:
            subprocess.CalledProcessError: If the installation fails.
        """
        command = f"{self.nvm_source_cmd} install {shlex.quote(version)}"  # Quote the version
        self._run_command(command)
        logging.info(f"Successfully installed NodeJS version: {version}")


    def uninstall_node(self, version: str) -> None:
        """
        Uninstalls a specific NodeJS version using NVM.

        Args:
            version: The NodeJS version to uninstall (e.g., "16", "18.1.0").

        Raises:
            subprocess.CalledProcessError: If the uninstallation fails.
        """
        command = f"{self.nvm_source_cmd} uninstall {shlex.quote(version)}"
        self._run_command(command)
        logging.info(f"Successfully uninstalled NodeJS version: {version}")



    def use_node(self, version: str) -> None:
        """
        Sets the active NodeJS version using NVM.

        Args:
            version: The NodeJS version to use (e.g., "16", "18.1.0", "system").

        Raises:
            subprocess.CalledProcessError: If setting the version fails.
        """
        command = f"{self.nvm_source_cmd} use {shlex.quote(version)}"
        self._run_command(command)
        logging.info(f"Now using NodeJS version: {version}")


    def execute_script(self, script_path: str, args: list[str] = None) -> str:
        """
        Executes a Node script with the currently active NodeJS version.

        Args:
            script_path: The path to the Node script.
            args: A list of arguments to pass to the script.

        Returns:
            The standard output of the script.

        Raises:
            FileNotFoundError: If the script file does not exist.
            subprocess.CalledProcessError: If the script execution fails.
        """
        if not os.path.exists(script_path):
            raise FileNotFoundError(f"Script file not found: {script_path}")

        args_str = " ".join(shlex.quote(arg) for arg in args) if args else "" # Quote each argument

        command = f"node {shlex.quote(script_path)} {args_str}"  # Quote the script path
        return self._run_command(command)

    def list_installed_versions(self) -> list[str]:
        """
        Lists all installed NodeJS versions using NVM.

        Returns:
            A list of installed NodeJS versions.

        Raises:
            subprocess.CalledProcessError: If listing versions fails.
        """
        command = f"{self.nvm_source_cmd} ls"
        output = self._run_command(command)
        versions = [line.strip() for line in output.splitlines() if line.strip() and "->" not in line]
        return versions


if __name__ == "__main__":
    # Example usage (you might need to adjust paths and versions)
    try:
        manager = NodeJsManager()

        # Install NodeJS version 16
        try:
            manager.install_node("16")
        except Exception as e:
            print(f"Error installing NodeJS: {e}")

        # Use NodeJS version 16 for subsequent commands
        try:
            manager.use_node("16")
        except Exception as e:
            print(f"Error using NodeJS: {e}")

        # Create a simple test script
        test_script_path = "test_script.js"
        with open(test_script_path, "w") as f:
            f.write("console.log('Hello from Node.js!');\n")
            f.write("console.log('Arguments:', process.argv.slice(2));\n")


        # Execute the Node script
        try:
            result = manager.execute_script(test_script_path, args