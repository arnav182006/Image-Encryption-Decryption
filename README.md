# Image Encryption Project

A secure and modular image encryption application featuring both a Graphical User Interface (GUI) and a Command Line Interface (CLI). This project allows users to encrypt and decrypt images using various algorithms.

## Features

- **GUI Interface**: Easy-to-use interface for selecting images and encryption keys.
- **CLI Interface**: For power users and automation.
- **Secure Encryption**: Modular core logic supporting multiple encryption methods.
- **Logging**: Integrated activity logging for tracking operations.
- **Batch Processing**: Capability to handle multiple files.

## Project Structure

- `main.py`: Entry point for the application.
- `cli.py`: Command Line Interface implementation.
- `src/`: Core logic, GUI components, and utilities.
- `requirements.txt`: Project dependencies.

## Installation

1. Clone the repository:
   ```bash
   git clone <your-repository-url>
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the main application:
```bash
python main.py
```

## License

This project is licensed under the MIT License.
