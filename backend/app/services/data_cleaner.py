import pandas as pd
import numpy as np
import re
import logging
from typing import Dict, Any, List, Tuple

logger = logging.getLogger(__name__)

# ────────────────────────────────────────────────────────
# SECTOR NORMALISATION
# From CSVs: Mining, Powerline, Renewables, Railways,
#            Construction, Others, DSP, Tender,
#            Security and Surveillance, Aviation, Manufacturing
# ────────────────────────────────────────────────────────
SECTOR_MAP = {
    # Mining variants
    "mining": "Mining",
    "mine": "Mining",
    "mines": "Mining",
    # Powerline variants
    "powerline": "Powerline",
    "power line": "Powerline",
    "power-line": "Powerline",
    "pl": "Powerline",
    # Renewables variants
    "renewables": "Renewables",
    "renewable": "Renewables",
    "renewable energy": "Renewables",
    "solar": "Renewables",
    "wind": "Renewables",
    # Railways variants
    "railways": "Railways",
    "railway": "Railways",
    "rail": "Railways",
    "road/rail survey": "Railways",
    # Construction variants
    "construction": "Construction",
    "infrastructure": "Construction",
    # DSP
    "dsp": "DSP",
    "digital sky platform": "DSP",
    # Others
    "others": "Others",
    "other": "Others",
    "misc": "Others",
    "miscellaneous": "Others",
    # Tender
    "tender": "Tender",
    # Security and Surveillance
    "security and surveillance": "Security and Surveillance",
    "surveillance": "Security and Surveillance",
    "security": "Security and Surveillance",
    # Aviation
    "aviation": "Aviation",
    # Manufacturing
    "manufacturing": "Manufacturing",
}

# ────────────────────────────────────────────────────────
# EXECUTION STATUS NORMALISATION (Work Orders board)
# ────────────────────────────────────────────────────────
EXEC_STATUS_MAP = {
    "completed": "Completed",
    "complete": "Completed",
    "done": "Completed",
    "fully completed": "Completed",
    "partial completed": "Partial Completed",
    "partially completed": "Partial Completed",
    "partial": "Partial Completed",
    "ongoing": "Ongoing",
    "in progress": "Ongoing",
    "in-progress": "Ongoing",
    "wip": "Ongoing",
    "active": "Ongoing",
    "not started": "Not Started",
    "not yet started": "Not Started",
    "pending": "Not Started",
    "pause / struck": "Pause / Struck",
    "pause/struck": "Pause / Struck",
    "paused": "Pause / Struck",
    "stuck": "Pause / Struck",
    "hold": "Pause / Struck",
    "on hold": "Pause / Struck",
    "executed until current month": "Ongoing",
    "details pending from client": "Pending Client",
    "details pending": "Pending Client",
    "client pending": "Pending Client",
}

# ────────────────────────────────────────────────────────
# DEAL STATUS / STAGE NORMALISATION (Deals board)
# ────────────────────────────────────────────────────────
DEAL_STATUS_MAP = {
    "open": "Open",
    "won": "Won",
    "dead": "Dead",
    "lost": "Dead",
    "on hold": "On Hold",
}

# Lettered deal stage normalisation (A. through O.)
DEAL_STAGE_ORDER = [
    "A. Lead Generated",
    "B. Sales Qualified Leads",
    "C. Demo Done",
    "D. Feasibility",
    "E. Proposal/Commercials Sent",
    "F. Negotiations",
    "G. Project Won",
    "H. Work Order Received",
    "I. POC",
    "J. Invoice sent",
    "K. Amount Accrued",
    "L. Project Lost",
    "M. Projects On Hold",
    "N. Not relevant at the moment",
    "O. Not Relevant at all",
    "Project Completed",
]

def _normalise_stage(raw: str) -> str:
    if not raw or str(raw).strip() == "":
        return "Unknown"
    r = str(raw).strip()
    for s in DEAL_STAGE_ORDER:
        if r.lower().startswith(s[0].lower() + ".") or r.lower() == s.lower():
            return s
    if "project completed" in r.lower():
        return "Project Completed"
    if "work order" in r.lower():
        return "H. Work Order Received"
    if "invoice" in r.lower():
        return "J. Invoice sent"
    if "won" in r.lower() and "project" in r.lower():
        return "G. Project Won"
    if "lost" in r.lower() or "dead" in r.lower():
        return "L. Project Lost"
    if "hold" in r.lower() or "on hold" in r.lower():
        return "M. Projects On Hold"
    if "poc" in r.lower() or "proof" in r.lower():
        return "I. POC"
    if "negotia" in r.lower():
        return "F. Negotiations"
    if "proposal" in r.lower() or "commercial" in r.lower():
        return "E. Proposal/Commercials Sent"
    if "feasib" in r.lower():
        return "D. Feasibility"
    if "demo" in r.lower():
        return "C. Demo Done"
    if "qualified" in r.lower():
        return "B. Sales Qualified Leads"
    if "lead" in r.lower():
        return "A. Lead Generated"
    return r

# ────────────────────────────────────────────────────────
# INVOICE / BILLING STATUS NORMALISATION
# ────────────────────────────────────────────────────────
INVOICE_STATUS_MAP = {
    "fully billed": "Fully Billed",
    "fully  billed": "Fully Billed",
    "billed": "Fully Billed",
    "billed- visit": "Fully Billed",          # e.g. "Billed- Visit 7"
    "partially billed": "Partially Billed",
    "partial billed": "Partially Billed",
    "partially  billed": "Partially Billed",
    "not billed yet": "Not Billed",
    "not billed": "Not Billed",
    "unbilled": "Not Billed",
    "stuck": "Stuck",
    "not billable": "Not Billable",
    "update required": "Update Required",
}

# ────────────────────────────────────────────────────────
# NUMERIC CLEANING
# ────────────────────────────────────────────────────────
_BAD_VALUES = {"#value!", "#n/a", "#ref!", "#div/0!", "1.2332", "1.455176", "0.1.2332"}

def _clean_numeric(raw: Any) -> float:
    """
    Robust float coercion:
    - Strips currency symbols, commas
    - Returns 0.0 for blanks, #VALUE!, known error sentinels, negatives due to formula errors
    """
    if pd.isna(raw):
        return 0.0
    s = str(raw).strip().replace(",", "").replace("₹", "").replace("Rs.", "").replace("INR", "")
    # Known Excel/Monday error tokens
    if s.lower() in _BAD_VALUES or s == "" or s == "-":
        return 0.0
    # Strip trailing/leading non-numeric noise
    s = re.sub(r"[^\d.\-]", "", s)
    if s in ("", ".", "-", "-."):
        return 0.0
    try:
        val = float(s)
        return val if val >= 0 else 0.0  # Negative is likely a formula error
    except (ValueError, OverflowError):
        return 0.0

# ────────────────────────────────────────────────────────
# DATE CLEANING
# ────────────────────────────────────────────────────────
_DATE_FORMATS = [
    "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y",
    "%d %b %Y", "%d %B %Y", "%b %d, %Y", "%B %d, %Y",
    "%Y/%m/%d",
]

def _clean_date(raw: Any) -> str:
    if pd.isna(raw) or str(raw).strip() == "":
        return ""
    s = str(raw).strip()
    for fmt in _DATE_FORMATS:
        try:
            return pd.to_datetime(s, format=fmt).strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            continue
    try:
        return pd.to_datetime(s, infer_datetime_format=True, dayfirst=True).strftime("%Y-%m-%d")
    except Exception:
        return ""

# ────────────────────────────────────────────────────────
# MAIN CLEANER
# ────────────────────────────────────────────────────────
class DataCleaner:

    def parse_board_to_df(self, board_data: Dict[str, Any]) -> pd.DataFrame:
        """
        Convert raw Monday.com board dict → flat DataFrame.
        Each item becomes a row; column_values are spread as columns.
        """
        items = board_data.get("items_page", {}).get("items", [])
        rows = []
        for item in items:
            row = {"item_id": item.get("id", ""), "item_name": item.get("name", ""), "created_at": item.get("created_at", "")}
            for cv in item.get("column_values", []):
                col_title = cv.get("id", "col")
                row[col_title] = cv.get("text", "")
            rows.append(row)
        return pd.DataFrame(rows) if rows else pd.DataFrame()

    def clean_work_orders(self, board_data: Dict[str, Any]) -> pd.DataFrame:
        df = self.parse_board_to_df(board_data)
        if df.empty:
            return df

        # ── 1. Column renames → canonical names
        col_map = {
            "item_name":         "deal_name",
            "col_customer":      "customer_code",
            "col_serial":        "serial_no",
            "col_nature":        "nature_of_work",
            "col_exec_status":   "execution_status",
            "col_delivery_date": "data_delivery_date",
            "col_po_date":       "date_of_po",
            "col_doc_type":      "document_type",
            "col_start_date":    "probable_start_date",
            "col_end_date":      "probable_end_date",
            "col_owner":         "owner_code",
            "col_sector":        "sector",
            "col_work_type":     "type_of_work",
            "col_software":      "software_platform",
            "col_invoice_date":  "last_invoice_date",
            "col_invoice_no":    "invoice_no",
            "col_amount_excl":   "amount_excl_gst",
            "col_amount_incl":   "amount_incl_gst",
            "col_billed_excl":   "billed_excl_gst",
            "col_billed_incl":   "billed_incl_gst",
            "col_collected":     "collected_amount",
            "col_to_bill_excl":  "amount_to_bill",
            "col_receivable":    "amount_receivable",
            "col_invoice_status":"invoice_status",
            "col_wo_status":     "wo_status",
            "col_billing_status":"billing_status",
        }
        df = df.rename(columns={k: v for k, v in col_map.items() if k in df.columns})

        # ── 2. Trim all string fields
        str_cols = df.select_dtypes(include="object").columns
        df[str_cols] = df[str_cols].apply(lambda col: col.map(lambda x: x.strip() if isinstance(x, str) else x))

        # ── 3. Fill missing strings
        for col in ["deal_name", "customer_code", "serial_no", "nature_of_work",
                    "owner_code", "sector", "type_of_work", "software_platform",
                    "document_type", "invoice_no", "wo_status", "billing_status"]:
            if col in df.columns:
                df[col] = df[col].replace({"": None}).fillna("Unknown")

        # ── 4. Normalise statuses
        if "execution_status" in df.columns:
            df["execution_status"] = df["execution_status"].apply(
                lambda x: EXEC_STATUS_MAP.get(str(x).strip().lower(), str(x).strip() if str(x).strip() else "Unknown")
            )
        if "invoice_status" in df.columns:
            df["invoice_status"] = df["invoice_status"].apply(
                lambda x: INVOICE_STATUS_MAP.get(str(x).strip().lower(), str(x).strip() if str(x).strip() else "Unknown")
            )

        # ── 5. Normalise sectors
        if "sector" in df.columns:
            df["sector"] = df["sector"].apply(
                lambda x: SECTOR_MAP.get(str(x).strip().lower(), str(x).strip() if str(x).strip() else "Others")
            )

        # ── 6. Normalise nature of work
        if "nature_of_work" in df.columns:
            nature_map = {
                "one time project": "One Time Project",
                "one-time project": "One Time Project",
                "onetime project": "One Time Project",
                "monthly contract": "Monthly Contract",
                "annual rate contract": "Annual Rate Contract",
                "arc": "Annual Rate Contract",
                "proof of concept": "Proof of Concept",
                "poc": "Proof of Concept",
            }
            df["nature_of_work"] = df["nature_of_work"].apply(
                lambda x: nature_map.get(str(x).strip().lower(), str(x).strip())
            )

        # ── 7. Clean numeric fields
        numeric_cols = [
            "amount_excl_gst", "amount_incl_gst",
            "billed_excl_gst", "billed_incl_gst",
            "collected_amount", "amount_to_bill", "amount_receivable"
        ]
        for col in numeric_cols:
            if col in df.columns:
                df[col] = df[col].apply(_clean_numeric)

        # ── 8. Clean dates
        for col in ["data_delivery_date", "date_of_po", "probable_start_date", "probable_end_date", "last_invoice_date"]:
            if col in df.columns:
                df[col] = df[col].apply(_clean_date)

        # ── 9. Remove true duplicates (same serial_no + customer_code + amount)
        if "serial_no" in df.columns and "customer_code" in df.columns:
            before = len(df)
            df = df.drop_duplicates(subset=["serial_no", "customer_code"], keep="first")
            removed = before - len(df)
            if removed:
                logger.info(f"DataCleaner: removed {removed} duplicate Work Order rows")

        # ── 10. Add derived columns
        if "amount_incl_gst" in df.columns and "billed_incl_gst" in df.columns:
            df["unbilled_amount"] = df["amount_incl_gst"] - df["billed_incl_gst"]
            df["unbilled_amount"] = df["unbilled_amount"].clip(lower=0)

        if "billed_incl_gst" in df.columns and "collected_amount" in df.columns:
            df["uncollected_amount"] = df["billed_incl_gst"] - df["collected_amount"]
            df["uncollected_amount"] = df["uncollected_amount"].clip(lower=0)

        logger.info(f"DataCleaner: Work Orders cleaned → {len(df)} rows")
        return df

    def clean_deals(self, board_data: Dict[str, Any]) -> pd.DataFrame:
        df = self.parse_board_to_df(board_data)
        if df.empty:
            return df

        # ── 1. Column renames
        col_map = {
            "item_name":          "deal_name",
            "col_owner":          "owner_code",
            "col_client":         "client_code",
            "col_status":         "deal_status",
            "col_close_date":     "actual_close_date",
            "col_prob":           "closure_probability",
            "col_deal_val":       "deal_value",
            "col_tent_close":     "tentative_close_date",
            "col_stage":          "deal_stage",
            "col_product":        "product_type",
            "col_sector":         "sector",
            "col_created_date":   "created_date",
        }
        df = df.rename(columns={k: v for k, v in col_map.items() if k in df.columns})

        # ── 2. Trim strings
        str_cols = df.select_dtypes(include="object").columns
        df[str_cols] = df[str_cols].apply(lambda col: col.map(lambda x: x.strip() if isinstance(x, str) else x))

        # ── 3. Fill missing categorical values
        for col in ["deal_name", "owner_code", "client_code", "product_type"]:
            if col in df.columns:
                df[col] = df[col].replace({"": None}).fillna("Unknown")

        # ── 4. Normalise deal status
        if "deal_status" in df.columns:
            df["deal_status"] = df["deal_status"].apply(
                lambda x: DEAL_STATUS_MAP.get(str(x).strip().lower(), str(x).strip() if str(x).strip() else "Unknown")
            )

        # ── 5. Normalise deal stage
        if "deal_stage" in df.columns:
            df["deal_stage"] = df["deal_stage"].apply(_normalise_stage)

        # ── 6. Normalise sector
        if "sector" in df.columns:
            df["sector"] = df["sector"].apply(
                lambda x: SECTOR_MAP.get(str(x).strip().lower(), str(x).strip() if str(x).strip() else "Others")
            )

        # ── 7. Normalise closure probability
        if "closure_probability" in df.columns:
            prob_map = {"high": "High", "medium": "Medium", "low": "Low", "": "Unknown"}
            df["closure_probability"] = df["closure_probability"].apply(
                lambda x: prob_map.get(str(x).strip().lower(), str(x).strip() if str(x).strip() else "Unknown")
            )

        # ── 8. Clean deal_value numeric
        if "deal_value" in df.columns:
            df["deal_value"] = df["deal_value"].apply(_clean_numeric)

        # ── 9. Clean dates
        for col in ["actual_close_date", "tentative_close_date", "created_date"]:
            if col in df.columns:
                df[col] = df[col].apply(_clean_date)

        # ── 10. Remove duplicates: same deal_name + client_code + deal_stage
        if "deal_name" in df.columns and "client_code" in df.columns and "deal_stage" in df.columns:
            before = len(df)
            df = df.drop_duplicates(subset=["deal_name", "client_code", "deal_stage"], keep="first")
            removed = before - len(df)
            if removed:
                logger.info(f"DataCleaner: removed {removed} duplicate Deal rows")

        # ── 11. Derive funnel-friendly columns
        if "deal_stage" in df.columns:
            active_stages = {
                "A. Lead Generated", "B. Sales Qualified Leads", "C. Demo Done",
                "D. Feasibility", "E. Proposal/Commercials Sent", "F. Negotiations"
            }
            won_stages = {"G. Project Won", "H. Work Order Received", "Project Completed"}
            lost_stages = {"L. Project Lost", "O. Not Relevant at all", "N. Not relevant at the moment"}
            hold_stages = {"M. Projects On Hold", "I. POC", "J. Invoice sent", "K. Amount Accrued"}

            def classify_stage(s):
                if s in active_stages:
                    return "Pipeline"
                if s in won_stages:
                    return "Won"
                if s in lost_stages:
                    return "Lost"
                if s in hold_stages:
                    return "On Hold"
                return "Unknown"

            df["funnel_category"] = df["deal_stage"].apply(classify_stage)

        logger.info(f"DataCleaner: Deals cleaned → {len(df)} rows")
        return df

    def clean_all(self, deals_board: Dict[str, Any], work_orders_board: Dict[str, Any]) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Main entry point – clean both boards and return (deals_df, work_orders_df)."""
        deals_df = self.clean_deals(deals_board)
        work_orders_df = self.clean_work_orders(work_orders_board)
        return deals_df, work_orders_df

data_cleaner = DataCleaner()
