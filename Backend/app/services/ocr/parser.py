import re
import logging
from typing import List, Optional
from app.schemas.ocr import OCRExtractedItem

logger = logging.getLogger(__name__)

# Complete list of noise keywords to filter out non-product lines
NOISE_KEYWORDS = {
    "total", "subtotal", "amount", "price", "invoice", "date", "supplier",
    "gst", "tax", "vat", "phone", "email", "address", "company", "customer",
    "page", "bill", "ship", "payment", "due", "balance", "qty", "description",
    "item description", "rate", "number", "tel", "fax", "website", "state name",
    "code :", "vehicle", "ack no", "irn", "dated", "e-way", "buyer", "consignee",
    "gstin", "fssai", "bank", "a/c", "ifs code", "branch", "transporter",
    "distance", "valid upto", "transaction", "supply type", "place of supply",
    "mode", "terms", "destination", "dispatch", "declaration", "arbitration",
    "interest", "payable", "jurisdiction", "courts", "signatory", "computer generated",
    "remarks", "declaration", "authorized", "bank name", "acc holder", "branch &",
    "approx distance", "transporter id", "vehicle no", "cewb no", "daga factory",
    "shanker nagar", "kumhari", "distt. durg", "chhattisgarh", "raipur", "gudiyari",
    "rizumal", "sadoramal", "vaidhya milk", "near daga", "daga factory",
    # Additional common invoice noise terms
    "cgst", "sgst", "igst", "utgst", "round off", "discount", "taxable", "hsn/sac",
    "sac", "hsn", "sl no", "sl.no", "serial no", "s.no", "s. no", "amount per", 
    "chargeable", "words", "rupees", "only", "e. & o.e", "signature", "delivery note",
    "reference", "order no", "despatch", "dispatched", "shipped", "original for buyer",
    "duplicate for transporter", "triplicate for supplier"
}

def is_noise_line(line: str) -> bool:
    line_lower = line.lower()
    
    # 1. Direct keyword check
    if any(keyword in line_lower for keyword in NOISE_KEYWORDS):
        return True
        
    # 2. Check if the line contains financial amounts / large values without letters
    # e.g., "8,75,000.00" or "₹ 9,18,750.00" or similar total-only or tax-only rows.
    # Count alphabet letters: if there are fewer than 3 alphabet letters and there are digits with decimals/currencies, it's noise.
    letters = re.sub(r"[^a-zA-Z]", "", line)
    if len(letters) < 3 and re.search(r"[\d\.,₹\$£€]", line):
        return True
        
    return False

def is_date(text: str) -> bool:
    return bool(re.search(r"\b\d{1,2}[-/\s]+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|[a-zA-Z]{3,9}|\d{1,2})[-/\s]+\d{2,4}\b", text, re.IGNORECASE))

def is_numeric_or_price_only(text: str) -> bool:
    text_clean = text.lower()
    for unit in ["bag", "bags", "kg", "kgs", "pcs", "nos", "box", "boxes", "pkts", "units", "pc", "no", "ctn", "ctns", "lt", "ltr", "ltrs", "case", "cases"]:
        text_clean = text_clean.replace(unit, "")
    text_clean = re.sub(r"[\d\s\.,\+\-₹\$&/*\(\)\[\]:]", "", text_clean)
    return len(text_clean) < 3


def clean_product_name(name: str) -> str:
    """
    Cleans up leading serial numbers (e.g. 1., 2), Item 1:, Sl.No 3:)
    and trailing punctuation/spaces from product names.
    """
    name = re.sub(
        r"^\s*(?:item|sl\.?\s*no\.?|s\.?\s*no\.?|no\.?|s\.?l\.?\s*no\.?)?\s*\d{1,3}[\s\.\)-/:]+",
        "",
        name,
        flags=re.IGNORECASE
    ).strip()
    name = re.sub(r"\s+", " ", name).strip()
    name = re.sub(r"[\s&,\-\*]+$", "", name).strip()
    return name


def extract_unit_price(line: str, qty: int) -> Optional[float]:
    # Find all float values (e.g. 679.29, 6,250.00, 2030.83, 16.98) including Indian number format
    matches = re.findall(r"\b\d+(?:[\.,]\d+)*\.\d{2}\b", line)
    prices = []
    for m in matches:
        clean_val = m.replace(",", "")
        try:
            val = float(clean_val)
            if val > 0:
                prices.append(val)
        except ValueError:
            pass

    if not prices:
        return None

    # Remove duplicates while keeping order
    unique_prices = []
    for p in prices:
        if p not in unique_prices:
            unique_prices.append(p)

    # Multi-price check for qty > 1: check if one price is approximately another price * qty
    if qty > 1 and len(unique_prices) > 1:
        for p1 in unique_prices:
            for p2 in unique_prices:
                if p1 == p2:
                    continue
                if abs(p1 - p2 * qty) < 0.05:
                    return p2
                if abs(p2 - p1 * qty) < 0.05:
                    return p1

    # Default fallback: return the first non-zero unique price
    return unique_prices[0]


class OCRParser:
    """
    Parses raw extracted OCR text into a list of structured item names, quantities, and prices.
    Specially optimized for invoices and e-Way bills to extract actual goods lines.
    """

    def parse_raw_text(self, text: str) -> List[OCRExtractedItem]:
        extracted_items: List[OCRExtractedItem] = []
        if not text:
            return extracted_items

        # JSON detection: if text looks like JSON (from Gemini), try to parse it directly
        stripped_text = text.strip()
        if (stripped_text.startswith("{") and stripped_text.endswith("}")) or (stripped_text.startswith("[") and stripped_text.endswith("]")):
            try:
                import json
                data = json.loads(stripped_text)
                items_list = []
                if isinstance(data, dict) and "items" in data:
                    items_list = data["items"]
                elif isinstance(data, list):
                    items_list = data
                
                parsed_list = []
                for it in items_list:
                    if isinstance(it, dict) and "item_name" in it:
                        qty = it.get("quantity_received") or it.get("quantity") or it.get("qty")
                        price_val = it.get("price") or it.get("unit_price") or it.get("rate")
                        if qty is not None:
                            try:
                                qty_val = int(qty)
                                if qty_val > 0:
                                    extracted_price = None
                                    if price_val is not None:
                                        try:
                                            extracted_price = float(price_val)
                                        except ValueError:
                                            pass
                                    parsed_list.append(
                                        OCRExtractedItem(
                                            item_name=str(it["item_name"]).strip(),
                                            quantity_received=qty_val,
                                            price=extracted_price
                                        )
                                    )
                            except ValueError:
                                pass
                if parsed_list:
                    return parsed_list
            except Exception as e:
                logger.warning(f"Failed to parse text as JSON, falling back to heuristic regex: {str(e)}")

        # 1. Custom block-based parser for multi-line OCR layouts with material codes (e.g. Mahindra)
        mat_pattern = r"\b(00\d{7,11}[A-Z0-9]*=?)"
        mat_matches = list(re.finditer(mat_pattern, text))
        
        if len(mat_matches) >= 1:
            blocks = []
            for i in range(len(mat_matches)):
                start_pos = mat_matches[i].start()
                end_pos = mat_matches[i+1].start() if i+1 < len(mat_matches) else len(text)
                
                # Check if "Total" or "Grand Total" is in the block, and truncate it there
                total_match = re.search(r"\b(Total|Grand Total)\b", text[start_pos:end_pos], re.IGNORECASE)
                if total_match:
                    end_pos = start_pos + total_match.start()
                    
                blocks.append((mat_matches[i].group(1), text[start_pos:end_pos]))
                
            block_items = []
            for mat_code, block_text in blocks:
                block_lines = [l.strip() for l in block_text.split("\n") if l.strip()]
                desc_parts = []
                for line in block_lines:
                    clean_line = line.replace(mat_code, "").strip()
                    clean_line = re.sub(r"^\s*(?:item|sl\.?\s*no\.?|s\.?\s*no\.?|no\.?|s\.?l\.?\s*no\.?)?\s*\d{1,3}[\s\.\)-/:]+", "", clean_line, flags=re.IGNORECASE).strip()
                    if is_noise_line(clean_line) or is_date(clean_line):
                        continue
                    if re.search(r"[a-zA-Z]", clean_line) and not is_numeric_or_price_only(clean_line):
                        line_clean = re.sub(r"\b(EA|UOM|GST|CGST|SGST|IGST|VAL|VALUE|QTY|DISCOUNT)\b", "", clean_line, flags=re.IGNORECASE).strip()
                        line_clean = re.sub(r"[\s&,\-\*]+$", "", line_clean).strip()
                        if len(line_clean) >= 2:
                            desc_parts.append(line_clean)
                            
                mat_clean = mat_code.replace("=", "").strip()
                desc_str = " ".join(desc_parts)
                desc_str = desc_str.replace(mat_clean, "").strip()
                desc_str = re.sub(r"^[\s\-\*|]+", "", desc_str).strip()
                desc_str = re.sub(r"[\s\-\*|]+$", "", desc_str).strip()
                
                item_name = f"{mat_clean} - {desc_str}" if desc_str else mat_clean
                item_name = clean_product_name(item_name)
                
                all_prices = []
                clean_block_text = re.sub(r"(\d+)\.\s*\n\s*(\d+)", r"\1.\2", block_text)
                price_matches = re.findall(r"\b\d+(?:[\.,]\d+)*\.\d{2}\b", clean_block_text)
                for pm in price_matches:
                    try:
                        val = float(pm.replace(",", ""))
                        if val > 0:
                            all_prices.append(val)
                    except ValueError:
                        pass
                        
                price = None
                if all_prices:
                    unique_prices = sorted(list(set(all_prices)), reverse=True)
                    if unique_prices:
                        price = unique_prices[0]
                        
                block_items.append(OCRExtractedItem(item_name=item_name, quantity_received=1, price=price))
                
            if block_items:
                return block_items

        lines = [line.strip() for line in text.split("\n") if line.strip()]
        processed_indices = set()

        # Iterate in reverse order (bottom to top) to process quantity lines before description blocks
        for idx in range(len(lines) - 1, -1, -1):
            original_line = lines[idx]
            line = original_line
            if idx in processed_indices:
                continue
            if is_noise_line(line) or is_date(line):
                continue

            # Check if it looks like a pipe-delimited table row
            if "|" in line:
                parts = [p.strip() for p in line.split("|") if p.strip()]
                if len(parts) >= 2:
                    # Determine description column
                    if len(parts) >= 3 and re.match(r"^\d+$", parts[0]):
                        desc_col = parts[1]
                        val_cols = parts[2:]
                    else:
                        desc_col = parts[0]
                        val_cols = parts[1:]

                    item_name = clean_product_name(desc_col)

                    # Extract all numeric values from remaining columns
                    numeric_vals = []
                    for col in val_cols:
                        num_matches = re.findall(r"\b\d+(?:[\.,]\d+)*\b", col)
                        for nm in num_matches:
                            try:
                                val = float(nm.replace(",", ""))
                                if val > 0:
                                    numeric_vals.append(val)
                            except ValueError:
                                pass

                    qty = 1
                    price = None
                    matched_factors = False

                    # Check if any two numeric values multiply to a third value (allowing 0.5% deviation or max 1.0 difference)
                    if len(numeric_vals) >= 3:
                        for val1 in numeric_vals:
                            for val2 in numeric_vals:
                                if val1 == val2:
                                    continue
                                for val3 in numeric_vals:
                                    if val3 == val1 or val3 == val2:
                                        continue
                                    if abs(val1 * val2 - val3) < max(1.0, val3 * 0.005):
                                        # Determine which one is quantity (integer or closer to integer)
                                        is_val1_int = abs(val1 - round(val1)) < 0.01
                                        is_val2_int = abs(val2 - round(val2)) < 0.01
                                        if is_val1_int and not is_val2_int:
                                            qty = int(round(val1))
                                            price = val2
                                        elif is_val2_int and not is_val1_int:
                                            qty = int(round(val2))
                                            price = val1
                                        else:
                                            # Default to smaller of the two as price, larger as quantity
                                            qty = int(max(val1, val2))
                                            price = min(val1, val2)
                                        matched_factors = True
                                        break
                                if matched_factors:
                                    break
                            if matched_factors:
                                break

                    # Fallback if no multiplication factors are matched
                    if not matched_factors:
                        # Extract quantity from the first numeric column
                        if val_cols:
                            qty_match = re.search(r"\b\d+\b", val_cols[0])
                            if qty_match:
                                qty = int(qty_match.group(0))
                        # Extract price from the remaining columns
                        price_cols = val_cols[1:] if len(val_cols) > 1 else val_cols
                        for col in price_cols:
                            price_match = re.search(r"\b\d+(?:\.\d{2})\b", col)
                            if price_match:
                                price = float(price_match.group(0))
                                break

                    extracted_items.append(OCRExtractedItem(item_name=item_name, quantity_received=qty, price=price))
                    processed_indices.add(idx)
                    continue

            # Pre-extract and clean trailing price from the end of the line if it exists
            # e.g., "Brake Pad 20 $40.00" -> price=40.00, line="Brake Pad 20"
            line_price = None
            price_match = re.search(r"\s+[\$₹]?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})|\d+(?:\.\d{2}))\s*$", line)
            if price_match:
                try:
                    line_price = float(price_match.group(1).replace(",", ""))
                    line = line[:price_match.start()].strip()
                except ValueError:
                    pass

            # Case 1: Quantity with a matching unit (e.g., "140 bag" or "140 BAG")
            unit_matches = list(re.finditer(
                r"\b(\d+)\s*(bag|bags|kg|kgs|pcs|nos|box|boxes|pkts|units|pc|no|ctn|ctns|lt|ltr|ltrs|case|cases|pack|packs|packet|packets|barrel|barrels)\b",
                line,
                re.IGNORECASE
            ))
            
            matched_valid = False
            for unit_match in unit_matches:
                qty = int(unit_match.group(1))
                
                # Prevent matching decimals/prices like ".00 bag"
                start_idx = unit_match.start(1)
                preceding_part = line[:start_idx]
                if start_idx > 0 and line[start_idx - 1] == '.':
                    continue
                if re.search(r"\.\d*$", preceding_part):
                    continue
                if qty < 1:
                    continue

                pre_text = line[:unit_match.start()].strip()
                pre_text = re.sub(r"^\s*\d{4,10}\b", "", pre_text).strip()
                pre_text = clean_product_name(pre_text)
                
                product_name = ""
                # If there's enough descriptive text on the same line before the quantity
                if len(pre_text) >= 3 and not is_numeric_or_price_only(pre_text):
                    product_name = pre_text
                else:
                    # Look back up to 3 lines (which is back_idx going smaller, as we are scanning upwards)
                    for back_idx in range(idx - 1, max(-1, idx - 4), -1):
                        back_line = lines[back_idx]
                        if is_noise_line(back_line) or is_date(back_line):
                            continue
                        if re.match(r"^[\d\s\.,\+\-₹\$&/*\(\)\[\]:]+$", back_line):
                            continue
                        
                        cleaned_line = clean_product_name(back_line)
                        
                        if len(cleaned_line) >= 3:
                            product_name = cleaned_line
                            processed_indices.add(back_idx) # Consumed line!
                            
                            # If description is short (e.g. "Loose"), check if we can prepend the line above it
                            if len(cleaned_line) < 15 and back_idx > 0:
                                prev_line = lines[back_idx - 1]
                                prev_cleaned = clean_product_name(prev_line)
                                prev_cleaned = re.sub(r"^\s*\d{4,10}\b", "", prev_cleaned).strip()
                                if len(prev_cleaned) >= 5 and not is_noise_line(prev_line) and not is_date(prev_line) and not re.match(r"^[\d\s\.,\+\-₹\$&/*\(\)\[\]:]+$", prev_line):
                                    product_name = prev_cleaned + " " + product_name
                                    processed_indices.add(back_idx - 1) # Consumed line!
                            break

                if product_name:
                    product_name = clean_product_name(product_name)
                    final_price = line_price if line_price is not None else extract_unit_price(original_line, qty)
                    extracted_items.append(OCRExtractedItem(item_name=product_name, quantity_received=qty, price=final_price))
                    processed_indices.add(idx)
                    matched_valid = True
                    break
            
            if matched_valid:
                continue

            # Case 2: Standard single-line match "Brake Pad 20"
            match_desc_qty = re.search(r"^(.+?)\s+(\d+)$", line)
            if match_desc_qty:
                item_name = match_desc_qty.group(1).strip()
                qty_str = match_desc_qty.group(2)
                try:
                    qty = int(qty_str)
                    item_name = clean_product_name(item_name)
                    if len(item_name) >= 3 and qty > 0 and qty < 10000 and not re.match(r"^[\d\s\.,\+\-₹\$&/*\(\)\[\]:]+$", item_name):
                        final_price = line_price if line_price is not None else extract_unit_price(original_line, qty)
                        extracted_items.append(OCRExtractedItem(item_name=item_name, quantity_received=qty, price=final_price))
                        processed_indices.add(idx)
                        continue
                except ValueError:
                    pass

            # Case 3: Quantity followed by description (e.g. "20 Brake Pad")
            match_qty_desc = re.search(r"^(\d+)\s*(?:x|\*|\-)?\s*(.+)$", line)
            if match_qty_desc:
                qty_str = match_qty_desc.group(1)
                item_name = match_qty_desc.group(2).strip()
                try:
                    qty = int(qty_str)
                    if len(item_name) >= 3 and qty > 0 and qty < 10000 and not re.match(r"^[\d\s\.,\+\-₹\$&/*\(\)\[\]:]+$", item_name):
                        item_name = clean_product_name(item_name)
                        final_price = line_price if line_price is not None else extract_unit_price(original_line, qty)
                        extracted_items.append(OCRExtractedItem(item_name=item_name, quantity_received=qty, price=final_price))
                        processed_indices.add(idx)
                        continue
                except ValueError:
                    pass

        # Reverse back to keep original top-to-bottom document order
        extracted_items.reverse()

        # Deduplicate the OCR extracted list to avoid duplicate entries when the same item
        # is parsed multiple times from different pages of the same document (e.g. Invoice + e-Way Bill).
        unique_items = []
        seen = set()
        for item in extracted_items:
            key = (item.item_name.lower(), item.quantity_received)
            if key not in seen:
                seen.add(key)
                unique_items.append(item)

        return unique_items


ocr_parser = OCRParser()
