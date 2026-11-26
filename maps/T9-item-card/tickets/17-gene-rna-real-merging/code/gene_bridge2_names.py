import re
def name_of(desc, entry_name):
    """copy of gene_bridge2.name_of (kept in its own module so that importing it does not import the reader)"""
    for tag in ('RecName: Full=', 'SubName: Full=', 'AltName: Full='):
        i = (desc or '').find(tag)
        if i >= 0:
            return re.split(r';\s|;$|\s\{ECO', desc[i + len(tag):])[0].strip()
    return entry_name
