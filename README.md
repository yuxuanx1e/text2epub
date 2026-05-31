# Generic Python EPUB Compiler

A lightweight, automated Python script to convert plain text manuscripts and image collections into beautifully formatted, distribution-ready EPUB e-books (optimized for platforms like Google Play Books).

## Features

- **Automated Chapter Parsing:** Dynamically splits your source text into structured ebook chapters using standard `Chapter X:` markers.
- **Advanced Poem/Stanza Support:** Built-in `<poem>` tag parser that automatically handles internal soft line breaks (`<br/>`) and preserves empty spaces between stanzas natively on e-readers.
- **Dynamic Image Gallery:** Packages an optional image appendix or photo gallery smoothly at the end of the linear book layout.
- **Platform Ready:** Auto-generates standard navigation components (`nav` structures, spine setups, and structural Table of Contents metadata) required by modern e-readers.

## Directory Structure

To run the compiler seamlessly, organize your local workspace as follows:

```text
your-project-folder/
│
├── text2epub_generic.py  # The compilation script
├── manuscript.txt        # Your plain text book file
│
└── images/               # Folder for images
    ├── cover.png         # Book cover image
    ├── image_1.jpg       # Gallery image 1
    ├── image_2.jpg       # Gallery image 2
    └── ...

```

## Setup & Requirements

1. Make sure you have Python installed.
2. Install the required ebook architecture libraries:

```bash
pip install EbookLib
```

## How to Use

1. Place your text file named `manuscript.txt` into the main directory.
2. Add your cover and internal content photos into the `assets/` folder.
3. Open `generate_epub.py` and customize the configuration block at the top of the file:

```python
AUTHOR_NAME = "Your Name"
BOOK_TITLE = "Your Amazing Title"
BOOK_LANGUAGE = "en"
```

4. Run the compilation engine:

```bash
python text2epub_generic.py
```

Your professionally structured e-book will be compiled immediately and saved as `compiled_book.epub`.

## Custom Text Formatting

* **Normal Prose:** Separate standard paragraphs with a clean blank double line break (`\n\n`) in your text file.
* **Poems / Quotes:** Wrap any multi-stanza poetry inside `<poem> ... </poem>` tags in your source text file to preserve specific formatting and clean indented alignments perfectly.

## License

This project is open-source and available under the [MIT License](https://www.google.com/search?q=LICENSE).
