import os
import csv
import re
import xml.etree.ElementTree as ET

excluded_files = ["metadata.xml", "auto_convert.pdf", "stamped.pdf"]
filename_error_msg = "FILL IN LATER"

def list_non_excluded_files(directory_path):
    # Check if the directory exists
    if not os.path.isdir(directory_path):
        print(f"Error: The directory '{directory_path}' does not exist.")
        return []

    # List all files in the directory, excluding the specified ones
    files = [
        f for f in os.listdir(directory_path)
        if os.path.isfile(os.path.join(directory_path, f)) and f not in excluded_files and not does_start_with_digit_dash(f)
    ]

    return files

def remove_xml_tags(text):
    return re.sub(r'<[^>]+>', '', text)
    
def does_start_with_digit_dash(text):
    return bool(re.match(r'^\d+-', text))

def get_script_dir():
    return os.path.dirname(os.path.abspath(__file__))

def list_folders():
    # Get the directory of the script
    script_dir = get_script_dir()

    return [f for f in os.listdir(script_dir) if os.path.isdir(os.path.join(script_dir, f))]
    

def list_folders_dir(dir_path):
    return [f for f in os.listdir(dir_path) if os.path.isdir(os.path.join(dir_path, f))]

def parse_metadata_xml(directory_path):
    # Define the metadata.xml file path
    xml_file_path = os.path.join(directory_path, "metadata.xml")

    # Check if the file exists
    if not os.path.isfile(xml_file_path):
        print(f"Error: 'metadata.xml' not found in {directory_path}")
        return None

    # Parse the XML file
    try:
        tree = ET.parse(xml_file_path)
        return tree.getroot()  # Return the root element for easy interaction
    except ET.ParseError as e:
        print(f"Error parsing 'metadata.xml': {e}")
        return None

def get_element_text(doc, el):
    element = doc.find(el)
    return element.text.strip() if element is not None else ""

def extract_single_author_elements(auth):
    inst = get_element_text(auth, "institution")
    lname = get_element_text(auth, "lname")
    fname = get_element_text(auth, "fname")
    mname = get_element_text(auth, "mname")
    org = get_element_text(auth, "organization")
    
    ret = []

    if len(org) > 0:
        ret.append(org)

    if len(lname) > 0 or len(fname) > 0:
        toAddStr = ""
        if len(lname) > 0 and len(fname) > 0:
            toAddStr = lname + ", " + fname
            if len(mname) > 0:
                toAddStr = toAddStr + " " + mname
        elif len(lname) > 0:
            toAddStr = toAddStr + lname
        else:
            toAddStr = toAddStr + fname
        if len(inst) > 0:
            if len(toAddStr) > 0:
                toAddStr = toAddStr + " (" + inst + ")"
            else:
                toAddStr = inst
        ret.append(toAddStr)

    return ret

def extract_all_author_elements(doc):
    ret = []
    authors_container = doc.find("authors")
    if authors_container is None:
        print("Warning: no <authors> tag found.")
        return ret

    authors = [author for author in authors_container.findall("author")]
    for a in authors:
        auth_extracted = extract_single_author_elements(a)
        for x in auth_extracted:
            ret.append(x)

    return ret

def extract_all_subject_elements(doc):
    ret = []
    disc_container = doc.find("disciplines")
    keyword_container = doc.find("keywords")
    if not disc_container is None:
        discs = [disc.text.strip() for disc in disc_container.findall("discipline") if disc.text]
        for d in discs:
            ret.append(d)
    if not keyword_container is None:
        keys = [key.text.strip() for key in keyword_container.findall("keyword") if key.text]
        for k in keys:
            ret.append(k)
    return ret

def extract_type_str(doc):
    pot_type = get_element_text(doc, "type")
    pot_doc_type = get_element_text(doc, "document-type")
    if len(pot_type) > 0 and len(pot_doc_type) > 0:
        if pot_type == pot_doc_type:
            return pot_type
        else:
            return pot_type + "; " + pot_doc_type
    else:
        return "" + pot_type + pot_doc_type

def create_csv(folder_name):
    # Get the directory of the script
    script_dir = get_script_dir()
    
    # Construct the full path of the folder
    folder_path = os.path.join(script_dir, folder_name)
    
    # Ensure the folder exists
    if not os.path.isdir(folder_path):
        print(f"Error: The folder '{folder_name}' does not exist.")
        return False
    
    inner_folders = list_folders_dir(folder_path)
    
    # Define the CSV file path
    csv_file_path = os.path.join(folder_path, "Dublin_Core_Metadata_Template.csv")

    headers = [
        "filename", "Contributor", "Coverage", "Creator", "Date", "Description", 
        "Format", "Identifier", "Language", "Publisher", "Relation", "Rights", 
        "Source", "Subject", "Title", "Type"
    ]

    # Create an empty CSV file
    with open(csv_file_path, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        for inn in inner_folders:
            row = get_data_row_from_inner_folder(folder_path, inn)
            writer.writerow(row)
        
    
    print(f"CSV file created: {csv_file_path}")
    return True

def get_data_row_from_inner_folder(outer_folder_path, inner_folder):
    full_path = os.path.join(outer_folder_path, inner_folder)
    ret_row = [
        "", "", "", "", "", "", 
        "", "", "", "", "", "", 
        "", "", "", ""
    ]

    #handle filename field
    valid_files = list_non_excluded_files(full_path)
    if len(valid_files) == 1:
        ret_row[0] = valid_files[0]

    #start xml handling
    xml_data = parse_metadata_xml(full_path)
    doc = xml_data.find("document")

    #handle creator field
    auth_strings = extract_all_author_elements(doc)
    if len(auth_strings) > 1:
        ret_row[3] = "; ".join(auth_strings)

    #handle date field
    date_str = get_element_text(doc, "publication-date")
    if len(date_str) >= 10:
        date_str = date_str[:10]
    ret_row[4] = date_str

    #handle description field
    ret_row[5] = remove_xml_tags(get_element_text(doc, "abstract"))

    #handle subject field
    subjs = extract_all_subject_elements(doc)
    ret_row[13] = "; ".join(subjs)

    #retrieve title
    ret_row[14] = get_element_text(doc, "title")

    #handle type field
    ret_row[15] = extract_type_str(doc)
    
    return ret_row

if __name__=="__main__":
    print("hello world")
    s_path = get_script_dir()
    asdf = list_folders()
    for x in asdf:
        print("Starting folder " + x)
        create_csv(x)
