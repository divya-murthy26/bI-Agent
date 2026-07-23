import httpx
import logging
from typing import Dict, Any, List, Optional, Tuple
from app.core.config import settings
from app.services.cache import cache

logger = logging.getLogger(__name__)

class MondayClient:
    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token or settings.MONDAY_API_TOKEN
        self.api_url = settings.MONDAY_API_URL

    async def fetch_board_data(self, board_id: str) -> Dict[str, Any]:
        cache_key = f"monday_board_{board_id}"
        cached_data = cache.get(cache_key)
        if cached_data:
            logger.info(f"Returning cached data for board {board_id}")
            return cached_data

        if not self.api_token:
            logger.warning("No MONDAY_API_TOKEN configured. Using realistic CSV-derived mock dataset.")
            mock_data = self._get_mock_board_data(board_id)
            cache.set(cache_key, mock_data, ttl=settings.CACHE_TTL_SECONDS)
            return mock_data

        headers = {
            "Authorization": self.api_token,
            "Content-Type": "application/json",
            "API-Version": "2023-10"
        }

        query = """
        query ($board_ids: [ID!]) {
          boards (ids: $board_ids) {
            id
            name
            columns { id title type }
            items_page {
              items {
                id
                name
                created_at
                column_values { id text value }
              }
            }
          }
        }
        """

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    self.api_url,
                    json={"query": query, "variables": {"board_ids": [board_id]}},
                    headers=headers
                )
            if response.status_code != 200:
                return self._get_mock_board_data(board_id)
            data = response.json()
            if "errors" in data:
                return self._get_mock_board_data(board_id)
            boards = data.get("data", {}).get("boards", [])
            if not boards:
                return self._get_mock_board_data(board_id)
            board_info = boards[0]
            cache.set(cache_key, board_info, ttl=settings.CACHE_TTL_SECONDS)
            return board_info
        except Exception as e:
            logger.error(f"Monday API error for board {board_id}: {str(e)}")
            return self._get_mock_board_data(board_id)

    async def get_all_boards(self) -> Tuple[Dict[str, Any], Dict[str, Any], bool]:
        deals_id = settings.MONDAY_DEALS_BOARD_ID or "deals_mock_board"
        work_orders_id = settings.MONDAY_WORK_ORDERS_BOARD_ID or "work_orders_mock_board"
        is_mock = not bool(self.api_token and settings.MONDAY_DEALS_BOARD_ID and settings.MONDAY_WORK_ORDERS_BOARD_ID)
        deals_data = await self.fetch_board_data(deals_id)
        work_orders_data = await self.fetch_board_data(work_orders_id)
        return deals_data, work_orders_data, is_mock

    def _get_mock_board_data(self, board_id: str) -> Dict[str, Any]:
        """
        Returns realistic mock datasets built from the actual user-provided CSV exports.
        Work Orders Tracker CSV: SDPLDEAL serial numbers, Indian INR billing, drone survey work types.
        Deal Funnel CSV: anime-masked deal names, lettered stages (A-O), sector breakdown.
        """
        if "work" in board_id.lower() or board_id == "work_orders_mock_board":
            return self._work_orders_board()
        else:
            return self._deals_board()

    def _work_orders_board(self) -> Dict[str, Any]:
        columns = [
            {"id": "col_deal_name",     "title": "Deal name masked",                      "type": "name"},
            {"id": "col_customer",      "title": "Customer Name Code",                    "type": "text"},
            {"id": "col_serial",        "title": "Serial #",                               "type": "text"},
            {"id": "col_nature",        "title": "Nature of Work",                         "type": "text"},
            {"id": "col_exec_status",   "title": "Execution Status",                       "type": "status"},
            {"id": "col_delivery_date", "title": "Data Delivery Date",                     "type": "date"},
            {"id": "col_po_date",       "title": "Date of PO/LOI",                        "type": "date"},
            {"id": "col_doc_type",      "title": "Document Type",                         "type": "text"},
            {"id": "col_start_date",    "title": "Probable Start Date",                   "type": "date"},
            {"id": "col_end_date",      "title": "Probable End Date",                     "type": "date"},
            {"id": "col_owner",         "title": "BD/KAM Personnel code",                 "type": "text"},
            {"id": "col_sector",        "title": "Sector",                                "type": "text"},
            {"id": "col_work_type",     "title": "Type of Work",                          "type": "text"},
            {"id": "col_software",      "title": "Is any Skylark software platform part", "type": "text"},
            {"id": "col_invoice_date",  "title": "Last invoice date",                     "type": "date"},
            {"id": "col_invoice_no",    "title": "latest invoice no.",                    "type": "text"},
            {"id": "col_amount_excl",   "title": "Amount in Rupees (Excl of GST)",        "type": "numeric"},
            {"id": "col_amount_incl",   "title": "Amount in Rupees (Incl of GST)",        "type": "numeric"},
            {"id": "col_billed_excl",   "title": "Billed Value in Rupees (Excl of GST.)", "type": "numeric"},
            {"id": "col_billed_incl",   "title": "Billed Value in Rupees (Incl of GST.)", "type": "numeric"},
            {"id": "col_collected",     "title": "Collected Amount in Rupees (Incl of GST.)", "type": "numeric"},
            {"id": "col_to_bill_excl",  "title": "Amount to be billed in Rs. (Exl. of GST)", "type": "numeric"},
            {"id": "col_receivable",    "title": "Amount Receivable",                     "type": "numeric"},
            {"id": "col_invoice_status","title": "Invoice Status",                         "type": "status"},
            {"id": "col_wo_status",     "title": "WO Status (billed)",                   "type": "status"},
            {"id": "col_billing_status","title": "Billing Status",                        "type": "status"},
        ]

        def item(id_, name, customer, serial, nature, exec_status, delivery, po_date, doc_type,
                 start, end, owner, sector, work_type, software, inv_date, inv_no,
                 amt_excl, amt_incl, billed_excl, billed_incl, collected, to_bill, receivable,
                 inv_status, wo_status, billing_status, created="2025-04-10T08:00:00Z"):
            return {
                "id": id_,
                "name": name,
                "created_at": created,
                "column_values": [
                    {"id": "col_customer",      "text": customer,        "value": customer},
                    {"id": "col_serial",        "text": serial,          "value": serial},
                    {"id": "col_nature",        "text": nature,          "value": nature},
                    {"id": "col_exec_status",   "text": exec_status,     "value": exec_status},
                    {"id": "col_delivery_date", "text": delivery,        "value": delivery},
                    {"id": "col_po_date",       "text": po_date,         "value": po_date},
                    {"id": "col_doc_type",      "text": doc_type,        "value": doc_type},
                    {"id": "col_start_date",    "text": start,           "value": start},
                    {"id": "col_end_date",      "text": end,             "value": end},
                    {"id": "col_owner",         "text": owner,           "value": owner},
                    {"id": "col_sector",        "text": sector,          "value": sector},
                    {"id": "col_work_type",     "text": work_type,       "value": work_type},
                    {"id": "col_software",      "text": software,        "value": software},
                    {"id": "col_invoice_date",  "text": inv_date,        "value": inv_date},
                    {"id": "col_invoice_no",    "text": inv_no,          "value": inv_no},
                    {"id": "col_amount_excl",   "text": str(amt_excl),   "value": str(amt_excl)},
                    {"id": "col_amount_incl",   "text": str(amt_incl),   "value": str(amt_incl)},
                    {"id": "col_billed_excl",   "text": str(billed_excl),"value": str(billed_excl)},
                    {"id": "col_billed_incl",   "text": str(billed_incl),"value": str(billed_incl)},
                    {"id": "col_collected",     "text": str(collected),  "value": str(collected)},
                    {"id": "col_to_bill_excl",  "text": str(to_bill),    "value": str(to_bill)},
                    {"id": "col_receivable",    "text": str(receivable), "value": str(receivable)},
                    {"id": "col_invoice_status","text": inv_status,      "value": inv_status},
                    {"id": "col_wo_status",     "text": wo_status,       "value": wo_status},
                    {"id": "col_billing_status","text": billing_status,  "value": billing_status},
                ]
            }

        items = [
            # Completed & Fully Billed
            item("wo_075","Scooby-Doo","WOCOMPANY_002","SDPLDEAL-075","One time Project",
                 "Completed","2025-09-27","2025-10-29","Purchase Order","2025-05-31","2025-06-03",
                 "OWNER_003","Mining","Raw images/videography","NONE",
                 "2026-01-14","SDPL/FY25-26/916",264398.08,311989.73,23959.68,28272.43,66880.14,264398.08,0,
                 "Fully Billed","Closed","Billed","2025-10-29T08:00:00Z"),
            item("wo_101","Appa","WOCOMPANY_038","SDPLDEAL-101","Proof of Concept",
                 "Not Started","","2025-07-31","Purchase Order","2025-08-11","2025-08-15",
                 "OWNER_002","Powerline","Powerline Inspection","NONE",
                 "","",154150,181897,184980,0,0,154150,0,
                 "Not Billed","Open","Partially Billed","2025-07-31T09:00:00Z"),
            item("wo_002","Sakura","WOCOMPANY_002","SDPLDEAL-002","Monthly Contract",
                 "Executed until current month","2025-12-31","2025-05-16","Purchase Order","2025-05-01","2026-04-30",
                 "OWNER_003","Mining","Volumetric survey","NONE",
                 "","",2984097.36,3521234.89,1215157.54,1433885.90,66880.14,2960137.68,28272.43,
                 "Partially Billed","Open","Partially Billed","2025-05-16T08:00:00Z"),
            item("wo_026","Alias_160","WOCOMPANY_051","SDPLDEAL-008","One time Project",
                 "Completed","2025-05-28","2025-04-10","Purchase Order","2025-04-20","2025-05-31",
                 "OWNER_001","Mining","Topography Survey: RGB","NONE",
                 "2025-08-06","SDPL/FY25-26/385",1198053.80,1413703.48,593662.48,700521.73,641154.92,0,59366.80,
                 "Fully Billed","Closed","Billed","2025-04-10T08:00:00Z"),
            item("wo_021","Mojo Jojo","WOCOMPANY_036","SDPLDEAL-021","One time Project",
                 "Completed","2025-05-09","2025-04-10","Purchase Order","2025-05-01","2025-05-31",
                 "OWNER_001","Mining","Topography Survey: RGB","NONE",
                 "2025-07-23","SDPL/FY25-26/366",770750,909485,380158.56,448587.11,371722.90,0,76864.21,
                 "Fully Billed","Closed","Billed","2025-04-10T08:00:00Z"),
            item("wo_026b","Tanjiro","WOCOMPANY_005","SDPLDEAL-026","One time Project",
                 "Pause / struck","","2025-04-10","Purchase Order","2025-05-01","2025-05-30",
                 "OWNER_001","Mining","Topography Survey: RGB","NONE",
                 "2025-09-06","SDPL/FY25-26/431",3995568,4714770.24,3662604,4321872.72,1405108.08,0,2916764.64,
                 "Partially Billed","Closed","Stuck","2025-04-10T08:00:00Z"),
            item("wo_030","Armin","WOCOMPANY_020","SDPLDEAL-030","One time Project",
                 "Details pending from Client","","2025-04-10","Purchase Order","2025-04-15","2025-05-30",
                 "OWNER_001","Mining","Topography Survey: RGB","NONE",
                 "","",643730.40,759601.87,0,0,0,50067.92,0,
                 "Update Required","Open","Update Required","2025-04-10T08:00:00Z"),
            item("wo_034","Naruto","WOCOMPANY_001","SDPLDEAL-034","One time Project",
                 "Ongoing","","2025-05-27","Purchase Order","2025-05-27","2025-06-30",
                 "OWNER_003","Renewables","Hydrology","NONE",
                 "2025-09-16","SDPL/FY25-26/455",308300,363794,308300,363794,120853.60,0,242940.40,
                 "Partially Billed","Closed","Update Required","2025-05-27T08:00:00Z"),
            item("wo_037","Inosuke","WOCOMPANY_045","SDPLDEAL-035","Proof of Concept",
                 "Ongoing","","2025-05-13","LOA/LOI","2025-06-01","2025-06-30",
                 "OWNER_003","Railways","Road/rail survey","NONE",
                 "2025-08-01","SDPL/FY25-26/372",476015.20,561697.94,476382.69,562131.58,562132.02,0,0,
                 "Fully Billed","Open","Billed","2025-05-13T08:00:00Z"),
            item("wo_063","Alias_160 (Annual)","WOCOMPANY_051","SDPLDEAL-063","Annual Rate Contract",
                 "Executed until current month","","2025-06-20","Email Confirmation","2025-06-23","2025-08-10",
                 "OWNER_001","Mining","Topography Survey: RGB","SPECTRA",
                 "2025-09-06","SDPL/FY25-26/435",2293752,2706627.36,680159.92,802588.70,397840.85,0,404747.85,
                 "Partially Billed","Closed","Billed","2025-06-20T08:00:00Z"),
            item("wo_050","Timon","WOCOMPANY_046","SDPLDEAL-050","Proof of Concept",
                 "Completed","","2025-04-10","Purchase Order","2025-05-15","2025-06-15",
                 "OWNER_001","Mining","Topography Survey: RGB","SPECTRA",
                 "2025-06-30","SDPL/FY25-26/103",321865.20,379800.94,166482,196448.76,196448.76,155383.20,0,
                 "Partially Billed","Closed","Billed","2025-04-10T08:00:00Z"),
            item("wo_095","Subaru","WOCOMPANY_019","SDPLDEAL-095","One time Project",
                 "Completed","","2025-06-21","LOA/LOI","2025-06-01","2025-06-30",
                 "OWNER_003","Mining","Topography Survey: RGB","NONE",
                 "2025-07-04","SDPL/FY25-26/120",215810,254655.80,215810,254655.80,254655.80,0,0,
                 "Fully Billed","Closed","Billed","2025-06-21T08:00:00Z"),
            item("wo_099","Goku","WOCOMPANY_003","SDPLDEAL-099","One time Project",
                 "Ongoing","","2024-07-22","Purchase Order","2024-07-30","2025-07-30",
                 "OWNER_003","Renewables","LiDAR Survey: LiDAR","NONE",
                 "","",2250751.55,2655886.83,2158261.92,2546749.07,562132.02,92489.63,2546749.07,
                 "Partially Billed","Open","Update Required","2024-07-22T08:00:00Z"),
            item("wo_128","Bugs Bunny","WOCOMPANY_028","SDPLDEAL-128","Annual Rate Contract",
                 "Completed","","2025-08-12","LOA/LOI","2025-08-20","2025-12-16",
                 "OWNER_003","Renewables","Solar Inspection","NONE",
                 "","",4986578.40,5972042.30,0,0,0,5061052.80,0,
                 "Not Billed","Open","Not Billable","2025-08-12T08:00:00Z"),
            item("wo_113","Alphonse","WOCOMPANY_009","SDPLDEAL-113","One time Project",
                 "Ongoing","","2025-03-31","Purchase Order","2025-04-01","2028-03-31",
                 "OWNER_004","Others","LiDAR Survey: LiDAR","SPECTRA",
                 "","",1065928.75,1257795.93,0,0,0,0,0,
                 "Not Billed","Open","Not Billable","2025-03-31T08:00:00Z"),
            # More items with data quality issues
            item("wo_missing","","WOCOMPANY_045","SDPLDEAL-189","Proof of Concept",  # MISSING NAME
                 "Not Started","","2025-06-01","Purchase Order","2025-06-15","2025-07-30",
                 "OWNER_004","Mining","LiDAR Survey: LiDAR","NONE",
                 "","",0,0,0,0,0,0,124084.53,
                 "Not Billed","Open","Not Billable","2025-06-01T08:00:00Z"),
            item("wo_stuck","Kaguya","WOCOMPANY_014","SDPLDEAL-127","Proof of Concept",
                 "Pause / struck","","2025-10-16","LOA/LOI","2025-12-01","2025-12-31",
                 "OWNER_003","Railways","Road/rail survey, LiDAR Survey: LiDAR","NONE",
                 "","",0,0,0,0,0,0,0,
                 "Stuck","Open","Stuck","2025-10-16T08:00:00Z"),
            item("wo_partial","Donkey","WOCOMPANY_040","SDPLDEAL-154","One time Project",
                 "Partial Completed","2025-12-18","2025-10-27","Purchase Order","2025-11-03","2025-12-01",
                 "OWNER_003","Railways","LiDAR Survey: LiDAR, Road/rail survey","NONE",
                 "","",3237150,3819837,0,0,0,3237150,0,
                 "Not Billed","Open","Update Required","2025-10-27T08:00:00Z"),
        ]

        return {"id": "work_orders_mock_board", "name": "Work Orders", "columns": columns, "items_page": {"items": items}}

    def _deals_board(self) -> Dict[str, Any]:
        columns = [
            {"id": "col_owner",          "title": "Owner code",         "type": "text"},
            {"id": "col_client",         "title": "Client Code",        "type": "text"},
            {"id": "col_status",         "title": "Deal Status",        "type": "status"},
            {"id": "col_close_date",     "title": "Close Date (A)",     "type": "date"},
            {"id": "col_prob",           "title": "Closure Probability","type": "text"},
            {"id": "col_deal_val",       "title": "Masked Deal value",  "type": "numeric"},
            {"id": "col_tent_close",     "title": "Tentative Close Date","type": "date"},
            {"id": "col_stage",          "title": "Deal Stage",         "type": "status"},
            {"id": "col_product",        "title": "Product deal",       "type": "text"},
            {"id": "col_sector",         "title": "Sector/service",     "type": "text"},
            {"id": "col_created_date",   "title": "Created Date",       "type": "date"},
        ]

        def deal(id_, name, owner, client, status, close_date, prob, deal_val,
                 tent_close, stage, product, sector, created):
            return {
                "id": id_,
                "name": name,
                "created_at": created + "T00:00:00Z" if created else "2025-01-01T00:00:00Z",
                "column_values": [
                    {"id": "col_owner",        "text": owner,     "value": owner},
                    {"id": "col_client",       "text": client,    "value": client},
                    {"id": "col_status",       "text": status,    "value": status},
                    {"id": "col_close_date",   "text": close_date,"value": close_date},
                    {"id": "col_prob",         "text": prob,      "value": prob},
                    {"id": "col_deal_val",     "text": str(deal_val), "value": str(deal_val)},
                    {"id": "col_tent_close",   "text": tent_close,"value": tent_close},
                    {"id": "col_stage",        "text": stage,     "value": stage},
                    {"id": "col_product",      "text": product,   "value": product},
                    {"id": "col_sector",       "text": sector,    "value": sector},
                    {"id": "col_created_date", "text": created,   "value": created},
                ]
            }

        items = [
            # --- OPEN DEALS (Active Pipeline) ---
            deal("d_001","Naruto","OWNER_001","COMPANY089","Open","","High",489360,"2026-02-26","B. Sales Qualified Leads","Service + Spectra","Mining","2025-12-26"),
            deal("d_002","Sasuke","OWNER_001","COMPANY091","Open","","","17616960","2026-02-28","B. Sales Qualified Leads","","Mining","2025-09-15"),
            deal("d_003","Sakura","OWNER_002","COMPANY046","Open","","Low",611700,"2026-02-26","E. Proposal/Commercials Sent","Pure Service","Powerline","2025-10-14"),
            deal("d_004","Sakura","OWNER_002","COMPANY124","Open","","Medium",2348928,"2026-03-20","E. Proposal/Commercials Sent","","Powerline","2025-11-12"),
            deal("d_005","Goku","OWNER_003","COMPANY067","Open","","Medium",4281900,"2026-01-31","H. Work Order Received","Spectra + DMO","DSP","2025-11-19"),
            deal("d_006","Luffy","OWNER_003","COMPANY093","Open","","High",6117000,"2026-03-25","F. Negotiations","Hardware","Powerline","2024-11-17"),
            deal("d_007","Levi","OWNER_003","COMPANY051","Open","","High",12234000,"2026-02-14","E. Proposal/Commercials Sent","Dock + DMO + Spectra + Service","DSP","2025-11-19"),
            deal("d_008","Tanjiro","OWNER_003","COMPANY161","Open","","High",1835100,"2026-01-08","F. Negotiations","Service + Spectra","Railways","2025-12-08"),
            deal("d_009","Tanjiro","OWNER_001","COMPANY039","Open","","High",489360,"2026-01-31","F. Negotiations","Pure Service","Railways","2026-01-08"),
            deal("d_010","Kakashi","OWNER_003","COMPANY021","Open","","Low",1223400,"2026-02-28","B. Sales Qualified Leads","Pure Service","Railways","2025-11-18"),
            deal("d_011","Zoro","OWNER_003","COMPANY067","Open","","Medium",3058500,"2026-01-15","B. Sales Qualified Leads","Pure Service","Tender","2025-11-19"),
            deal("d_012","Eren Yeager","OWNER_003","COMPANY068","Open","","Medium",5872320,"2026-01-31","F. Negotiations","Pure Service","Railways","2025-12-08"),
            deal("d_013","Sakura","OWNER_003","COMPANY111","Open","","Medium",7832265.52,"2026-01-31","E. Proposal/Commercials Sent","Pure Service","Railways","2025-09-15"),
            deal("d_014","Mikasa","OWNER_001","COMPANY050","Open","","Low",611696.33,"2025-12-15","F. Negotiations","Pure Service","Renewables","2025-12-08"),
            deal("d_015","Light Yagami","OWNER_003","COMPANY007","Open","","Medium",7340400,"2026-02-15","F. Negotiations","Dock + DMO","Mining","2025-12-01"),

            # --- WON DEALS (Closed Won Revenue) ---
            deal("d_w001","Bugs Bunny","OWNER_003","COMPANY126","Won","2025-11-21","High",2691480,"2025-11-21","G. Project Won","Pure Service","DSP","2025-11-19"),
            deal("d_w002","Mojo Jojo","OWNER_003","COMPANY069","Won","2025-09-15","High",5020833.60,"2025-09-15","G. Project Won","Pure Service","Railways","2025-09-15"),
            deal("d_w003","Alias_160","OWNER_001","COMPANY090","Won","2025-07-18","High",24249500.08,"2025-09-15","G. Project Won","Pure Service","Renewables","2025-07-28"),
            deal("d_w004","Alias_160","OWNER_001","COMPANY084","Won","2025-09-21","High",8719220.74,"2025-10-31","G. Project Won","Pure Service","Renewables","2025-07-28"),
            deal("d_w005","Alias_160","OWNER_002","COMPANY180","Won","2025-12-31","High",4127536.28,"2025-12-16","G. Project Won","Pure Service","Renewables","2025-11-27"),
            deal("d_w006","Alias_160","OWNER_001","COMPANY105","Won","2025-11-21","High",1368079.28,"2025-10-31","G. Project Won","Pure Service","Renewables","2025-07-28"),
            deal("d_w007","Alias_162","OWNER_001","COMPANY038","Won","2025-11-28","High",4786000,"2025-11-28","G. Project Won","Pure Service","Renewables","2025-11-27"),
            deal("d_w008","Alias_162","OWNER_002","COMPANY124","Won","2025-12-31","High",9089917.20,"2025-12-31","G. Project Won","Pure Service","Mining","2025-11-27"),
            deal("d_w009","Alias_162","OWNER_001","COMPANY086","Won","2025-12-17","High",1346654.40,"2025-12-16","G. Project Won","Pure Service","Renewables","2025-11-27"),
            deal("d_w010","Alias_162","OWNER_003","COMPANY111","Won","2026-01-12","High",4893600,"2026-01-12","G. Project Won","Pure Service","Mining","2025-11-27"),
            deal("d_w011","Vegeta","OWNER_001","COMPANY182","Won","2025-12-12","High",611700,"2025-12-12","G. Project Won","Pure Service","Renewables","2025-11-27"),
            deal("d_w012","Alias_165","OWNER_001","COMPANY184","Won","2025-12-12","High",422073,"2025-12-12","G. Project Won","Pure Service","Powerline","2025-11-27"),
            deal("d_w013","Alias_166","OWNER_001","COMPANY138","Won","2026-01-01","High",1223400,"2026-01-01","G. Project Won","Pure Service","Mining","2025-11-27"),
            deal("d_w014","Alias_168","OWNER_001","COMPANY139","Won","2026-01-01","High",610434,"2026-01-01","G. Project Won","Pure Service","Mining","2025-11-27"),
            deal("d_w015","Alias_172","OWNER_004","COMPANY181","Won","2026-01-08","High",467020,"2026-01-08","G. Project Won","Pure Service","Mining","2025-11-27"),
            deal("d_w016","Alias_173","OWNER_001","COMPANY170","Won","2026-01-01","High",215810,"2026-01-01","G. Project Won","Pure Service","Mining","2025-11-27"),
            deal("d_w017","Alias_174","OWNER_003","COMPANY132","Won","2026-01-15","High",1027656,"2026-01-15","G. Project Won","Pure Service","Renewables","2025-11-27"),
            deal("d_w018","Timon","OWNER_002","COMPANY125","Won","2025-08-29","High",4986578.40,"2025-08-29","H. Work Order Received","Service + Spectra","Renewables","2025-07-28"),
            deal("d_w019","Ben Tennyson","OWNER_003","COMPANY012","Won","","","54900.69","2025-12-31","H. Work Order Received","Spectra Deal","Renewables","2025-06-11"),
            deal("d_w020","Stitch","OWNER_003","COMPANY005","Won","","","550530","2025-05-30","H. Work Order Received","Pure Service","Mining","2025-05-14"),

            # --- DEAD DEALS (Lost) ---
            deal("d_d001","Alphonse","OWNER_003","COMPANY058","Dead","2025-06-19","Low",13457400,"2025-06-19","L. Project Lost","Pure Service","Mining","2025-05-14"),
            deal("d_d002","Alphonse","OWNER_003","COMPANY143","Dead","","","489360","2025-01-14","L. Project Lost","Pure Service","Renewables","2024-11-17"),
            deal("d_d003","Gojo","OWNER_005","COMPANY101","Dead","","","","2024-10-31","N. Not relevant at the moment","Pure Service","Others","2024-09-12"),
            deal("d_d004","Yuji Itadori","OWNER_006","COMPANY118","Dead","","","","2025-05-31","L. Project Lost","","Construction","2025-04-25"),
            deal("d_d005","Megumi","OWNER_002","COMPANY070","Dead","","","97872","2025-05-31","N. Not relevant at the moment","","Powerline","2025-04-25"),
            deal("d_d006","Subaru","OWNER_003","COMPANY145","Dead","","","","2025-07-31","O. Not Relevant at all","Pure Service","Mining","2025-05-14"),
            deal("d_d007","Frieza","OWNER_003","COMPANY195","Dead","","","","2025-08-31","O. Not Relevant at all","Pure Service","Mining","2025-05-14"),
            deal("d_d008","Erwin","OWNER_003","COMPANY200","Dead","","","","2025-10-31","E. Proposal/Commercials Sent","","Mining","2025-06-22"),
            deal("d_d009","Kaguya","OWNER_003","COMPANY014","Dead","","","","2025-08-31","O. Not Relevant at all","Pure Service","Railways","2025-07-28"),
            deal("d_d010","Alphonse","OWNER_003","COMPANY133","Dead","","","","2025-08-31","M. Projects On Hold","Pure Service","Mining","2025-07-28"),

            # DUPLICATE record - Data Quality Issue
            deal("d_d011","Alphonse","OWNER_003","COMPANY058","Dead","2025-06-19","Low",13457400,"2025-06-19","L. Project Lost","Pure Service","Mining","2025-05-14"),
        ]

        return {"id": "deals_mock_board", "name": "Deals", "columns": columns, "items_page": {"items": items}}

monday_client = MondayClient()
