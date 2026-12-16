
import pdfplumber

# if the pdf is password protected, you can pass the password as an argument

def load_file(path,password=None,laparams = { "line_overlap": 1 }): 
 with pdfplumber.open(path, password=password, laparams=laparams) as pdf:

     pages=pdf.pages[0]
     meta=pdf.metadata
     return pages,meta



 # converts the pdf to image and returns the image object

def to_image(path): 
   with pdfplumber.open(path) as pdf:

    pages=pdf.pages[10]
    im= pages.to_image(resolution=300)
    im.debug_tablefinder()
    im.show()
    im.save(r"C:\AI_CODES\PDFOPS\assets\ATTENTION IS ALL YOU NEED_2.png") 


# extract text,words,lines from the pdf 


def extract(path):
 with pdfplumber.open(path) as pdf:
  pages = pdf.pages[0]
  ext =  pages.extract_text()
  ext_1 = pages.extract_text_simple()
  ext_2 = pages.extract_words()
  ext_3 = pages.extract_text_lines()
  search = pages.search('embedding', regex=True,case=True)
  return ext, ext_1, ext_2, ext_3, search



# extracting tables from the pdf

def tables(path):
    with pdfplumber.open(path) as pdf:
     pages = pdf.pages[0]
     tab = pages.find_tables()
     return tab
            


# Extracting Actual Table Data (with Custom Settings)
def extract_tables_data(path):
    settings = {
        "vertical_strategy": "text",    # "lines", "lines_strict", "text", or "explicit"
        "horizontal_strategy": "text",
        "snap_tolerance": 3,
    }
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[0]
        # Returns a list of tables (each table is a list of rows)
        all_tables = page.extract_tables(table_settings=settings)
        # Or just the largest table on the page:
        main_table = page.extract_table(table_settings=settings)
        return all_tables, main_table


# Cropping & Removing Headers/Footers

def crop_page(path):
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[0]
        # Bounding box format: (x0, top, x1, bottom)
        header_box = (0, 0, page.width, 80)
        
        # Keep only what's inside the box
        cropped = page.crop(header_box)
        
        # Keep only objects fully inside / completely outside the box
        inside = page.within_bbox(header_box)
        no_header = page.outside_bbox(header_box)
        
        return no_header.extract_text()

# Filtering Objects (e.g., by Font Size or Type)

def filter_by_font_size(path, min_size=10):
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[0]
        # Keep only characters with font size >= min_size
        filtered = page.filter(lambda obj: obj.get("size", 0) >= min_size)
        return filtered.extract_text()

# Low-Level Object & Metadata Inspection

def inspect_objects(path):
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[0]
        return {
            "dimensions": (page.width, page.height),
            "chars_count": len(page.chars),       # Individual characters with font/coords
            "lines_count": len(page.lines),       # Straight lines
            "rects_count": len(page.rects),       # Rectangles
            "images": page.images,                # Embedded image metadata & bounding boxes
            "hyperlinks": page.hyperlinks,        # Clickable links on the page
            "annotations": page.annots,           # Comments/highlights
        }


