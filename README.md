# FileChecker Project

A Python project for checking files.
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