import os
import re
from ebooklib import epub

# ==============================================================================
# CONFIGURATION & FILE PATHS
# ==============================================================================
TXT_SOURCE_FILE = "manuscript.txt"
OUTPUT_EPUB_FILE = "compiled_book.epub"

# Assets folder setup
ASSETS_FOLDER = "images"
COVER_IMAGE_PATH = os.path.join(ASSETS_FOLDER, "cover.png")

# Image paths constructed dynamically inside the images directory
GALLERY_IMAGES = [
    os.path.join(ASSETS_FOLDER, "image_1.jpg"),
    os.path.join(ASSETS_FOLDER, "image_2.jpg"),
    os.path.join(ASSETS_FOLDER, "image_3.jpg"),
    os.path.join(ASSETS_FOLDER, "image_4.jpg"),
    os.path.join(ASSETS_FOLDER, "image_5.jpg"),
    os.path.join(ASSETS_FOLDER, "image_6.jpg"),
    os.path.join(ASSETS_FOLDER, "image_7.jpg"),
    os.path.join(ASSETS_FOLDER, "image_8.jpg"),
    os.path.join(ASSETS_FOLDER, "image_9.jpg"),
    os.path.join(ASSETS_FOLDER, "image_10.jpg")
]

AUTHOR_NAME = "Author Name"
BOOK_TITLE = "Book Title"
BOOK_LANGUAGE = "en"


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================
def source_text(filepath):
    """Reads the file and strips out the AI citation tags."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Source text file not found at: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    return content


def parse_chapters(text):
    """Splits text by 'Chapter X:' and returns a list of (title, body) tuples."""
    matches = list(re.finditer(r'(Chapter\s+\d+:\s+.*)', text))
    chapters = []

    for i, match in enumerate(matches):
        title = match.group(1).strip()
        start_idx = match.end()
        end_idx = matches[i + 1].start() if i + 1 < len(matches) else len(text)

        body = text[start_idx:end_idx].strip()
        chapters.append((title, body))

    return chapters


def convert_text_to_html_paragraphs(text):
    """
    Dynamically identifies and formats poems and prose using explicit tags.
    """
    html_content = ""

    # 1. Isolate and process the poem if the tags exist
    poem_match = re.search(r'<poem>(.*?)</poem>', text, re.DOTALL)

    if poem_match:
        raw_poem = poem_match.group(1).strip()
        stanzas = raw_poem.split('\n\n')

        poem_html = ""
        for stanza in stanzas:
            stanza_clean = stanza.strip()
            if stanza_clean:
                lines = stanza_clean.split('\n')
                formatted_lines = "<br/>".join([l.strip() for l in lines])
                poem_html += f'<div style="margin-left: 10%; margin-bottom: 1.5em; font-style: italic; line-height: 1.6;">{formatted_lines}</div>\n'

        text = text.replace(poem_match.group(0), poem_html)

    # 2. Process all normal prose paragraphs remaining
    blocks = text.split('\n\n')
    for block in blocks:
        block_clean = block.strip()
        if not block_clean:
            continue

        if '<div style="margin-left: 10%;' in block_clean:
            html_content += block_clean + "\n"
        else:
            processed_prose = block_clean.replace('\n', ' ')
            html_content += f"<p>{processed_prose}</p>\n"

    return html_content


# ==============================================================================
# MAIN EPUB GENERATION
# ==============================================================================
def create_epub():
    book = epub.EpubBook()

    # 1. Set Metadata
    book.set_title(BOOK_TITLE)
    book.set_language(BOOK_LANGUAGE)
    book.add_author(AUTHOR_NAME)

    # 2. Add Cover Image
    if os.path.exists(COVER_IMAGE_PATH):
        with open(COVER_IMAGE_PATH, 'rb') as img_f:
            book.set_cover("cover.jpg", img_f.read())
        print(f"Cover image added: {COVER_IMAGE_PATH}")
    else:
        print(f"Warning: Cover image not found at '{COVER_IMAGE_PATH}'. Skipping cover.")

    # 3. Load and parse the transcript text
    print("Processing transcript text...")
    raw_text = source_text(TXT_SOURCE_FILE)
    parsed_chapters = parse_chapters(raw_text)

    epub_chapters = []

    # 4. Generate Chapter Items
    for index, (title, body_text) in enumerate(parsed_chapters, start=1):
        filename = f"chapter_{index}.xhtml"
        chap = epub.EpubHtml(title=title, file_name=filename, lang=BOOK_LANGUAGE)

        html_paragraphs = convert_text_to_html_paragraphs(body_text)

        chap.content = f"""
        <!DOCTYPE html>
        <html>
        <head><title>{title}</title></head>
        <body>
            <h2>{title}</h2>
            {html_paragraphs}
        </body>
        </html>
        """
        book.add_item(chap)
        epub_chapters.append(chap)

    # 5. Generate Photo Gallery Section (At the end of the book)
    gallery_html_content = ""

    print("Processing local photo gallery...")
    for idx, img_path in enumerate(GALLERY_IMAGES, start=1):
        if os.path.exists(img_path):
            ext = os.path.splitext(img_path)[1].lower().replace('.', '')
            mime_type = f"image/{'jpeg' if ext in ['jpg', 'jpeg'] else ext}"

            epub_img_name = f"images/gallery_{idx}.{ext}"

            with open(img_path, 'rb') as f:
                epub_img = epub.EpubItem(
                    uid=f"img_{idx}",
                    file_name=epub_img_name,
                    media_type=mime_type,
                    content=f.read()
                )
                book.add_item(epub_img)

            gallery_html_content += f"""
            <div style="text-align: center; margin-bottom: 20px;">
                <img src="{epub_img_name}" alt="Gallery Image {idx}" style="max-width: 100%; height: auto;"/>
                <p style="font-size: 0.9em; color: #555;">Image #{idx}</p>
            </div>
            """
        else:
            print(f"Warning: Gallery image asset not found at '{img_path}'. Skipping.")

    if gallery_html_content:
        gallery_chapter = epub.EpubHtml(title="Gallery", file_name="gallery.xhtml", lang=BOOK_LANGUAGE)
        gallery_chapter.content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Gallery</title>
        </head>
        <body>
            <h2>Gallery</h2>
            {gallery_html_content}
        </body>
        </html>
        """
        book.add_item(gallery_chapter)
        epub_chapters.append(gallery_chapter)

    # 6. Setup Table of Contents (TOC) & Book Navigation Architecture
    book.toc = tuple(epub_chapters)

    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    book.spine = ['nav'] + epub_chapters

    # 7. Compile and Write the file
    print(f"Compiling components into final EPUB container...")
    epub.write_epub(OUTPUT_EPUB_FILE, book, {})
    print(f"Success! Saved compilation package to: {OUTPUT_EPUB_FILE}")


if __name__ == "__main__":
    create_epub()