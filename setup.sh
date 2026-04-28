#!/bin/bash

# Spectre OSINT Tool Installation Script
# This script installs the package in editable mode for development
# Uses --user flag for user-level installation (no sudo required)

set -e

echo "Installing Spectre OSINT Tool..."

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Install the package in editable mode for current user
echo "Installing Python package in editable mode (user installation)..."
pip install --user -e .

echo ""
echo "✓ Installation complete!"
echo ""
echo "The 'spectre' command is now available for your user account."
echo ""
echo "If the command is not found, add ~/.local/bin to your PATH:"
echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
echo "  echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc  # or ~/.zshrc"
echo ""
echo "To get started:"
echo "  1. Run 'spectre config-setup' to configure API keys"
echo "  2. Run 'spectre --help' to see available commands"
echo "  3. Run 'spectre list-modules' to see available OSINT modules"
echo ""
echo "Example usage:"
echo "  spectre search --email user@example.com"
echo "  spectre search --phone +1234567890"
echo "  spectre search --name 'John Doe'"
echo ""
