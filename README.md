# FileChecker Project

FileChecker is a lightweight desktop application that helps you quickly analyze the space usage of files and folders on your system. With a simple graphical interface, it allows users to see how storage is distributed and identify which files are consuming the most space.

## System Requirements

- **Operating System:** Windows 10/11 (recommended), or Linux/Mac (with Python 3.7+)
- **Python Version:** Python 3.7 or higher
- **RAM:** 4 GB minimum (8 GB recommended for large folders)
- **Disk Space:** At least 100 MB free for app and dependencies
- **Dependencies:**
  - tkinter (usually included with Python)
  - pyinstaller (for .exe creation, optional)
  - Any other packages listed in `requirements.txt`
- **Permissions:**
  - Read/write access to folders you want to analyze
  - Admin rights may be required to scan protected system folders or drives

## 📱 Platform Support

**This application is designed for desktop operating systems only (Windows, macOS, Linux).**
**Android and other mobile platforms are not supported.**

## Features

- Scan directories for files
- Check file types and sizes
- Generate summary reports
- Customizable file filters

## Installation

1. Clone the repository:
    ```bash
    git clone https://github.com/yourusername/FileChecker.git
    ```
2. Navigate to the project directory:
    ```bash
    cd FileChecker
    ```
3. (Optional) Create and activate a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```
4. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

Run the main script with:
```bash
python file_checker.py [options]
```

### Example

```bash
python file_checker.py --path ./myfolder --report summary.txt
```

## Command Line Options

| Option         | Description                       |
|----------------|-----------------------------------|
| `--path`       | Directory to scan                 |
| `--report`     | Output report file                |
| `--type`       | Filter by file type (e.g., `.txt`)|
| `--min-size`   | Minimum file size in bytes        |

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/YourFeature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/YourFeature`)
5. Open a pull request

## Contact


For questions or suggestions, open an issue or contact [prashantk4747@gmail.com]
