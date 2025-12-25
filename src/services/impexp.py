import pandas as pd
import io
import logging
from typing import List, Dict, Any, Union
from src.services.database import db

# Define columns for Excel
COLUMNS = ["Name", "Day", "Month", "Year", "Note"]

async def export_birthdays_to_excel(user_id: int) -> Union[bytes, None]:
    """
    Fetches user's birthdays and returns an Excel file as bytes.
    """
    try:
        birthdays = await db.get_user_birthdays(user_id)
        if not birthdays:
            return None
        
        # Convert to list of dicts
        data = []
        for b in birthdays:
            data.append({
                "Name": b['name'],
                "Day": b['day'],
                "Month": b['month'],
                "Year": b['year'] if b['year'] else "",
                "Note": "" # Placeholder
            })
            
        df = pd.DataFrame(data, columns=COLUMNS)
        
        # Save to buffer
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Birthdays')
        
        output.seek(0)
        return output.getvalue()
    except Exception as e:
        logging.error(f"Export error: {e}")
        return None

async def import_birthdays_from_file(user_id: int, file_content: bytes) -> Dict[str, int]:
    """
    Parses Excel/CSV file and adds birthdays to DB.
    Returns stats: {'added': 5, 'failed': 0}
    """
    stats = {'added': 0, 'failed': 0}
    try:
        # Load into DataFrame (try excel, then csv)
        try:
            df = pd.read_excel(io.BytesIO(file_content))
        except:
            try:
                df = pd.read_csv(io.BytesIO(file_content))
            except:
                return stats # Unknown format

        # Iterate rows
        for _, row in df.iterrows():
            try:
                # Basic validation
                name = str(row.get("Name", "")).strip()
                day = int(row.get("Day", 0))
                month = int(row.get("Month", 0))
                year = row.get("Year")
                
                if pd.isna(year) or year == "":
                    year = None
                else:
                    year = int(year)
                
                if name and 1 <= day <= 31 and 1 <= month <= 12:
                    await db.add_birthday(user_id, name, day, month, year)
                    stats['added'] += 1
                else:
                    stats['failed'] += 1
            except Exception as e:
                logging.error(f"Row import error: {e}")
                stats['failed'] += 1
                
    except Exception as e:
        logging.error(f"Import file error: {e}")
    
    return stats
