import xml.etree.ElementTree as ET
import pandas as pd
import glob

# Namespaces
namespaces = {
    'oai_dc': 'http://www.openarchives.org/OAI/2.0/oai_dc/',
    'dc': 'http://purl.org/dc/elements/1.1/'
}

records = []

# Process all XML files
for xml_file in sorted(glob.glob('edited_xml/ar-2018-011-*.xml')):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    
    # Extract DC metadata
    dc_element = root.find('.//oai_dc:dc', namespaces)
    
    if dc_element is not None:
        # Handle multiple values for repeating fields
        subjects = dc_element.findall('dc:subject', namespaces)
        identifiers = dc_element.findall('dc:identifier', namespaces)
        formats = dc_element.findall('dc:format', namespaces)
        coverages = dc_element.findall('dc:coverage', namespaces)
        
        record = {
            'source_file': xml_file,
            'title': dc_element.findtext('dc:title', '', namespaces),
            'creator': dc_element.findtext('dc:creator', '', namespaces),
            'contributor': dc_element.findtext('dc:contributor', '', namespaces),
            'date': dc_element.findtext('dc:date', '', namespaces),
            'type': dc_element.findtext('dc:type', '', namespaces),
            'language': dc_element.findtext('dc:language', '', namespaces),
            'description': dc_element.findtext('dc:description', '', namespaces),
            
            # Multiple subjects - join with pipe separator
            'subjects': ' | '.join([s.text for s in subjects if s.text]),
            
            # Multiple identifiers
            'identifiers': ' | '.join([i.text for i in identifiers if i.text]),
            
            # Multiple formats
            'formats': ' | '.join([f.text for f in formats if f.text]),
            
            # Multiple coverages
            'coverage': ' | '.join([c.text for c in coverages if c.text]),
        }
        
        records.append(record)

# Create DataFrame and export to CSV

df = pd.DataFrame(records)

# Reorder columns for user-friendliness (most important first)
column_order = [
    'source_file',
    'title', 
    'creator',
    'date',
    'description',
    'type',
    'subjects',
    'language',
    'contributor',
    'formats',
    'identifiers',
    'coverage'
]

df = df[column_order]

# Export to CSV
output_file = 'oai_dc_metadata.csv'
df.to_csv(output_file, index=False, encoding='utf-8')

print(f"✅ Successfully converted {len(records)} XML records to {output_file}")
print(f"\nPreview of first 3 rows:")
print(df[['source_file', 'title', 'creator', 'date']].head(3))