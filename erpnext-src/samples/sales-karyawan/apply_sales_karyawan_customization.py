import json

import frappe
from frappe.utils import add_days, getdate, nowdate


COMPANY = "PT Budi Medika Nusantara"
COMPANY_ABBR = "BMN"
WORKSPACE_NAME = "Sales Karyawan"
REPORT_NAME = "Sales Karyawan Performance"
CHART_NAME = "Top Sales Karyawan"
SIDEBAR_NAME = "Sales Karyawan"
DESKTOP_ICON_NAME = "Sales Karyawan"
DEFAULT_WAREHOUSE = "Showroom - BMN"
SALES_DEPARTMENT = f"Sales - {COMPANY_ABBR}"
PRICE_LIST = "Jual BMN"
TARGET_VARIANCE_REPORT = "Sales Person Target Variance Based On Item Group"
MONTHLY_DISTRIBUTION_NAME = "Sales Karyawan Monthly Distribution"

NUMBER_CARDS = {
    "omzet": "Sales Karyawan - Omzet",
    "orders": "Sales Karyawan - Orders",
    "active_reps": "Sales Karyawan - Active Reps",
}

EMPLOYEES = [
    {
        "employee_name": "Andi Pratama",
        "first_name": "Andi",
        "last_name": "Pratama",
        "gender": "Male",
        "designation": "Sales Representative",
        "date_of_birth": "1991-05-12",
        "date_of_joining": "2025-01-10",
    },
    {
        "employee_name": "Siti Maharani",
        "first_name": "Siti",
        "last_name": "Maharani",
        "gender": "Female",
        "designation": "Sales Representative",
        "date_of_birth": "1993-08-21",
        "date_of_joining": "2025-02-01",
    },
    {
        "employee_name": "Rizky Saputra",
        "first_name": "Rizky",
        "last_name": "Saputra",
        "gender": "Male",
        "designation": "Sales Representative",
        "date_of_birth": "1990-11-03",
        "date_of_joining": "2025-01-20",
    },
]

SALES_ORDERS = [
    {
        "po_no": "SK-202602-001",
        "transaction_date": "2026-02-24",
        "customer": "RS Sehat Sentosa",
        "sales_person": "Siti Maharani",
        "items": [
            {"item_code": "ALKES-TERM-001", "qty": 3, "rate": 850000},
        ],
    },
    {
        "po_no": "SK-202602-002",
        "transaction_date": "2026-02-28",
        "customer": "Klinik Budi Husada",
        "sales_person": "Rizky Saputra",
        "items": [
            {"item_code": "ALKES-TENS-001", "qty": 3, "rate": 475000},
            {"item_code": "ALKES-MASK-001", "qty": 20, "rate": 28000},
        ],
    },
    {
        "po_no": "SK-202603-001",
        "transaction_date": "2026-03-03",
        "customer": "RS Sehat Sentosa",
        "sales_person": "Andi Pratama",
        "items": [
            {"item_code": "ALKES-TERM-001", "qty": 4, "rate": 850000},
            {"item_code": "ALKES-GEL-001", "qty": 2, "rate": 145000},
        ],
    },
    {
        "po_no": "SK-202603-002",
        "transaction_date": "2026-03-05",
        "customer": "Klinik Budi Husada",
        "sales_person": "Siti Maharani",
        "items": [
            {"item_code": "ALKES-TENS-001", "qty": 5, "rate": 475000},
        ],
    },
    {
        "po_no": "SK-202603-003",
        "transaction_date": "2026-03-07",
        "customer": "Laboratorium CekLab",
        "sales_person": "Rizky Saputra",
        "items": [
            {"item_code": "ALKES-NEB-001", "qty": 2, "rate": 1250000},
            {"item_code": "ALKES-GEL-001", "qty": 3, "rate": 145000},
        ],
    },
    {
        "po_no": "SK-202603-004",
        "transaction_date": "2026-03-10",
        "customer": "PT Mitra Distribusi Medika",
        "sales_person": "Andi Pratama",
        "items": [
            {"item_code": "ALKES-MASK-001", "qty": 40, "rate": 28000},
            {"item_code": "ALKES-SYR-001", "qty": 2000, "rate": 1800},
        ],
    },
]

SALES_TARGETS = {
    "Andi Pratama": 12000000,
    "Siti Maharani": 9000000,
    "Rizky Saputra": 8500000,
}

REPORT_SCRIPT_TEMPLATE = """
filters = filters or {}
company = filters.get("company") or __DEFAULT_COMPANY__
to_date = filters.get("to_date") or frappe.utils.nowdate()
fiscal_year = filters.get("fiscal_year")
if not fiscal_year:
    fiscal_year_row = frappe.db.sql(
        \"\"\"
        SELECT name
        FROM `tabFiscal Year`
        WHERE %(to_date)s BETWEEN year_start_date AND year_end_date
        ORDER BY year_start_date DESC
        LIMIT 1
        \"\"\",
        {"to_date": to_date},
        as_dict=True,
    )
    fiscal_year = fiscal_year_row[0]["name"] if fiscal_year_row else None

from_date = filters.get("from_date")
if not from_date and fiscal_year:
    from_date = frappe.db.get_value("Fiscal Year", fiscal_year, "year_start_date")
if not from_date:
    from_date = frappe.utils.add_months(to_date, -2)

sales_person_filter = filters.get("sales_person")
territory_filter = filters.get("territory")

columns = [
    {"label": "Rank", "fieldname": "rank", "fieldtype": "Int", "width": 70},
    {"label": "Sales Person", "fieldname": "sales_person", "fieldtype": "Link", "options": "Sales Person", "width": 180},
    {"label": "Employee", "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 140},
    {"label": "Employee Name", "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
    {"label": "Sales Orders", "fieldname": "sales_orders", "fieldtype": "Int", "width": 110},
    {"label": "Total Sales", "fieldname": "total_sales", "fieldtype": "Currency", "width": 150},
    {"label": "Annual Target", "fieldname": "annual_target", "fieldtype": "Currency", "width": 150},
    {"label": "Gap to Target", "fieldname": "gap_to_target", "fieldtype": "Currency", "width": 150},
    {"label": "Achievement %", "fieldname": "achievement_pct", "fieldtype": "Percent", "width": 120},
    {"label": "Average Order", "fieldname": "average_order_value", "fieldtype": "Currency", "width": 150},
    {"label": "Territories", "fieldname": "territories", "fieldtype": "Data", "width": 180},
    {"label": "Last Order", "fieldname": "last_order_date", "fieldtype": "Date", "width": 110},
]

values = {
    "company": company,
    "fiscal_year": fiscal_year,
    "from_date": from_date,
    "to_date": to_date,
    "sales_person": sales_person_filter,
    "territory": territory_filter,
}

rows = frappe.db.sql(
    \"\"\"
    SELECT
        st.sales_person AS sales_person,
        MAX(sp.employee) AS employee,
        MAX(emp.employee_name) AS employee_name,
        ROUND(SUM(so.base_rounded_total * IFNULL(st.allocated_percentage, 0) / 100), 2) AS total_sales,
        COUNT(DISTINCT so.name) AS sales_orders,
        GROUP_CONCAT(DISTINCT so.territory ORDER BY so.territory SEPARATOR ', ') AS territories,
        MAX(so.transaction_date) AS last_order_date
    FROM `tabSales Team` st
    INNER JOIN `tabSales Order` so
        ON so.name = st.parent
       AND st.parenttype = 'Sales Order'
    LEFT JOIN `tabSales Person` sp
        ON sp.name = st.sales_person
    LEFT JOIN `tabEmployee` emp
        ON emp.name = sp.employee
    WHERE so.docstatus = 1
      AND so.company = %(company)s
      AND so.transaction_date BETWEEN %(from_date)s AND %(to_date)s
      AND (%(sales_person)s IS NULL OR st.sales_person = %(sales_person)s)
      AND (%(territory)s IS NULL OR so.territory = %(territory)s)
    GROUP BY st.sales_person
    ORDER BY total_sales DESC, sales_orders DESC, st.sales_person ASC
    \"\"\",
    values,
    as_dict=True,
)

target_rows = frappe.db.sql(
    \"\"\"
    SELECT
        parent AS sales_person,
        ROUND(SUM(target_amount), 2) AS annual_target
    FROM `tabTarget Detail`
    WHERE parenttype = 'Sales Person'
      AND fiscal_year = %(fiscal_year)s
    GROUP BY parent
    \"\"\",
    values,
    as_dict=True,
)

target_map = {}
for row in target_rows:
    target_map[row.get("sales_person")] = row.get("annual_target") or 0

data_rows = []
for index, row in enumerate(rows, start=1):
    total_sales = row.get("total_sales") or 0
    sales_orders = row.get("sales_orders") or 0
    annual_target = target_map.get(row.get("sales_person")) or 0
    gap_to_target = annual_target - total_sales
    achievement_pct = (total_sales / annual_target) * 100 if annual_target else 0
    average_order_value = (total_sales / sales_orders) if sales_orders else 0
    data_rows.append(
        {
            "rank": index,
            "sales_person": row.get("sales_person"),
            "employee": row.get("employee"),
            "employee_name": row.get("employee_name") or row.get("sales_person"),
            "sales_orders": sales_orders,
            "total_sales": total_sales,
            "annual_target": annual_target,
            "gap_to_target": gap_to_target,
            "achievement_pct": achievement_pct,
            "average_order_value": average_order_value,
            "territories": row.get("territories"),
            "last_order_date": row.get("last_order_date"),
        }
    )

chart = None
summary = []
if data_rows:
    labels = [row["employee_name"] for row in data_rows[:5]]
    actual_values = [row["total_sales"] for row in data_rows[:5]]
    target_values = [row["annual_target"] for row in data_rows[:5]]
    total_sales = sum(row["total_sales"] for row in data_rows)
    total_target = sum(row["annual_target"] for row in data_rows)
    total_orders = sum(row["sales_orders"] for row in data_rows)
    coverage_pct = (total_sales / total_target) * 100 if total_target else 0
    top_rep = data_rows[0]

    chart = {
        "data": {
            "labels": labels,
            "datasets": [
                {"name": "Actual Sales", "values": actual_values},
                {"name": "Annual Target", "values": target_values},
            ],
        },
        "type": "bar",
        "fieldtype": "Currency",
        "colors": ["#1f3c88"],
        "barOptions": {"spaceRatio": 0.2},
    }

    summary = [
        {
            "label": "Total Sales",
            "value": total_sales,
            "indicator": "Blue",
            "datatype": "Currency",
        },
        {
            "label": "Sales Orders",
            "value": total_orders,
            "indicator": "Green",
            "datatype": "Int",
        },
        {
            "label": "Target Coverage %",
            "value": coverage_pct,
            "indicator": "Purple",
            "datatype": "Percent",
        },
        {
            "label": "Top Performer",
            "value": top_rep["employee_name"],
            "indicator": "Orange",
            "datatype": "Data",
        },
    ]

data = [columns, data_rows, None, chart, summary]
"""

REPORT_JAVASCRIPT_TEMPLATE = """
frappe.query_reports["Sales Karyawan Performance"] = {
    filters: [
        {
            fieldname: "company",
            label: __("Company"),
            fieldtype: "Link",
            options: "Company",
            reqd: 1,
            default: __DEFAULT_COMPANY__,
        },
        {
            fieldname: "fiscal_year",
            label: __("Fiscal Year"),
            fieldtype: "Link",
            options: "Fiscal Year",
            reqd: 1,
            default: __DEFAULT_FISCAL_YEAR__,
        },
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date",
            reqd: 1,
            default: __DEFAULT_FROM_DATE__,
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date",
            reqd: 1,
            default: frappe.datetime.nowdate(),
        },
        {
            fieldname: "sales_person",
            label: __("Sales Person"),
            fieldtype: "Link",
            options: "Sales Person",
        },
        {
            fieldname: "territory",
            label: __("Territory"),
            fieldtype: "Link",
            options: "Territory",
        },
    ],
};
"""


def build_report_script():
    return REPORT_SCRIPT_TEMPLATE.replace("__DEFAULT_COMPANY__", json.dumps(COMPANY)).strip()


def build_report_javascript(fiscal_year, from_date):
    script = REPORT_JAVASCRIPT_TEMPLATE
    script = script.replace("__DEFAULT_COMPANY__", json.dumps(COMPANY))
    script = script.replace("__DEFAULT_FISCAL_YEAR__", json.dumps(fiscal_year))
    script = script.replace("__DEFAULT_FROM_DATE__", json.dumps(from_date))
    return script.strip()


def sync_doc(doctype, lookup, values, child_tables=None):
    name = frappe.db.exists(doctype, lookup)
    doc = frappe.get_doc(doctype, name) if name else frappe.new_doc(doctype)

    for fieldname, value in values.items():
        doc.set(fieldname, value)

    for fieldname, rows in (child_tables or {}).items():
        doc.set(fieldname, [])
        for row in rows:
            doc.append(fieldname, row)

    if name:
        doc.save(ignore_permissions=True)
    else:
        doc.insert(ignore_permissions=True)

    return doc


def ensure_employee(row):
    values = {
        "doctype": "Employee",
        "naming_series": "HR-EMP-",
        "company": COMPANY,
        "department": SALES_DEPARTMENT,
        "designation": row["designation"],
        "employee_name": row["employee_name"],
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "gender": row["gender"],
        "status": "Active",
        "date_of_birth": row["date_of_birth"],
        "date_of_joining": row["date_of_joining"],
        "create_user_permission": 0,
    }
    return sync_doc("Employee", {"employee_name": row["employee_name"], "company": COMPANY}, values)


def ensure_sales_person(employee, employee_name):
    values = {
        "doctype": "Sales Person",
        "sales_person_name": employee_name,
        "parent_sales_person": "Sales Team",
        "is_group": 0,
        "enabled": 1,
        "employee": employee.name,
        "department": SALES_DEPARTMENT,
        "commission_rate": 0,
    }
    return sync_doc("Sales Person", {"sales_person_name": employee_name}, values)


def get_current_fiscal_year():
    fiscal_year = frappe.db.sql(
        """
        SELECT name
        FROM `tabFiscal Year`
        WHERE %(today)s BETWEEN year_start_date AND year_end_date
        ORDER BY year_start_date DESC
        LIMIT 1
        """,
        {"today": nowdate()},
        as_dict=True,
    )
    if fiscal_year:
        return fiscal_year[0]["name"]

    fallback = frappe.db.get_value("Fiscal Year", {}, "name")
    if not fallback:
        frappe.throw("No Fiscal Year found for Sales Karyawan setup.")
    return fallback


def get_fiscal_year_start_date(fiscal_year):
    fiscal_year_start = frappe.db.get_value("Fiscal Year", fiscal_year, "year_start_date")
    if not fiscal_year_start:
        frappe.throw(f"Fiscal Year {fiscal_year} has no start date.")
    return str(fiscal_year_start)


def ensure_monthly_distribution(fiscal_year):
    distribution = frappe.db.exists("Monthly Distribution", {"distribution_id": MONTHLY_DISTRIBUTION_NAME})
    doc = frappe.get_doc("Monthly Distribution", distribution) if distribution else frappe.new_doc("Monthly Distribution")

    doc.distribution_id = MONTHLY_DISTRIBUTION_NAME
    doc.fiscal_year = fiscal_year
    doc.set("percentages", [])
    doc.get_months()

    if distribution:
        doc.save(ignore_permissions=True)
    else:
        doc.insert(ignore_permissions=True)

    return doc


def ensure_sales_person_targets(sales_people, fiscal_year, distribution_name):
    for sales_person_name, annual_target in SALES_TARGETS.items():
        doc = frappe.get_doc("Sales Person", sales_people[sales_person_name].name)
        retained_rows = []
        for row in doc.get("targets") or []:
            if row.fiscal_year != fiscal_year:
                retained_rows.append(
                    {
                        "item_group": row.item_group,
                        "fiscal_year": row.fiscal_year,
                        "target_qty": row.target_qty,
                        "target_amount": row.target_amount,
                        "distribution_id": row.distribution_id,
                    }
                )

        retained_rows.append(
            {
                "fiscal_year": fiscal_year,
                "target_qty": 0,
                "target_amount": annual_target,
                "distribution_id": distribution_name,
            }
        )

        doc.set("targets", [])
        for row in retained_rows:
            doc.append("targets", row)
        doc.save(ignore_permissions=True)


def create_sales_order(order, sales_people):
    existing = frappe.db.exists("Sales Order", {"po_no": order["po_no"], "company": COMPANY})
    if existing:
        return frappe.get_doc("Sales Order", existing)

    doc = frappe.new_doc("Sales Order")
    doc.company = COMPANY
    doc.customer = order["customer"]
    doc.currency = "IDR"
    doc.selling_price_list = PRICE_LIST
    doc.transaction_date = order["transaction_date"]
    doc.delivery_date = add_days(getdate(order["transaction_date"]), 7)
    doc.po_no = order["po_no"]
    doc.order_type = "Sales"
    doc.set_warehouse = DEFAULT_WAREHOUSE

    for item in order["items"]:
        doc.append(
            "items",
            {
                "item_code": item["item_code"],
                "qty": item["qty"],
                "rate": item["rate"],
                "warehouse": DEFAULT_WAREHOUSE,
            },
        )

    doc.set(
        "sales_team",
        [
            {
                "sales_person": sales_people[order["sales_person"]].name,
                "allocated_percentage": 100,
            }
        ],
    )

    doc.insert(ignore_permissions=True)
    doc.submit()
    return doc


def ensure_report(fiscal_year, from_date):
    values = {
        "doctype": "Report",
        "report_name": REPORT_NAME,
        "ref_doctype": "Sales Order",
        "module": "Selling",
        "report_type": "Script Report",
        "is_standard": "No",
        "disabled": 0,
        "prepared_report": 0,
        "add_total_row": 0,
        "add_translate_data": 0,
        "report_script": build_report_script(),
        "javascript": build_report_javascript(fiscal_year, from_date),
    }
    return sync_doc("Report", {"report_name": REPORT_NAME}, values)


def ensure_chart(fiscal_year):
    values = {
        "doctype": "Dashboard Chart",
        "chart_name": CHART_NAME,
        "module": "Selling",
        "chart_type": "Report",
        "report_name": REPORT_NAME,
        "use_report_chart": 1,
        "type": "Bar",
        "timeseries": 0,
        "is_public": 1,
        "is_standard": 0,
        "dynamic_filters_json": "{}",
        "filters_json": json.dumps(
            {
                "company": COMPANY,
                "fiscal_year": fiscal_year,
            }
        ),
        "custom_options": json.dumps(
            {
                "type": "bar",
                "axisOptions": {"shortenYAxisNumbers": 1},
                "barOptions": {"spaceRatio": 0.2},
            }
        ),
    }
    return sync_doc("Dashboard Chart", {"chart_name": CHART_NAME}, values)


def ensure_number_cards():
    sync_doc(
        "Number Card",
        {"label": NUMBER_CARDS["omzet"]},
        {
            "doctype": "Number Card",
            "label": NUMBER_CARDS["omzet"],
            "module": "Selling",
            "type": "Document Type",
            "document_type": "Sales Order",
            "function": "Sum",
            "aggregate_function_based_on": "base_rounded_total",
            "report_function": "Sum",
            "is_public": 1,
            "is_standard": 0,
            "stats_time_interval": "Weekly",
            "show_percentage_stats": 0,
            "filters_json": json.dumps(
                [
                    ["Sales Order", "company", "=", COMPANY],
                    ["Sales Order", "transaction_date", "Timespan", "this month"],
                    ["Sales Order", "docstatus", "=", "1"],
                ]
            ),
            "dynamic_filters_json": "[]",
        },
    )

    sync_doc(
        "Number Card",
        {"label": NUMBER_CARDS["orders"]},
        {
            "doctype": "Number Card",
            "label": NUMBER_CARDS["orders"],
            "module": "Selling",
            "type": "Document Type",
            "document_type": "Sales Order",
            "function": "Count",
            "is_public": 1,
            "is_standard": 0,
            "stats_time_interval": "Weekly",
            "show_percentage_stats": 0,
            "filters_json": json.dumps(
                [
                    ["Sales Order", "company", "=", COMPANY],
                    ["Sales Order", "transaction_date", "Timespan", "this month"],
                    ["Sales Order", "docstatus", "=", "1"],
                ]
            ),
            "dynamic_filters_json": "[]",
        },
    )

    sync_doc(
        "Number Card",
        {"label": NUMBER_CARDS["active_reps"]},
        {
            "doctype": "Number Card",
            "label": NUMBER_CARDS["active_reps"],
            "module": "Selling",
            "type": "Document Type",
            "document_type": "Employee",
            "function": "Count",
            "is_public": 1,
            "is_standard": 0,
            "stats_time_interval": "Monthly",
            "show_percentage_stats": 0,
            "filters_json": json.dumps(
                [
                    ["Employee", "company", "=", COMPANY],
                    ["Employee", "status", "=", "Active"],
                    ["Employee", "department", "=", SALES_DEPARTMENT],
                ]
            ),
            "dynamic_filters_json": "[]",
        },
    )


def ensure_workspace():
    shortcuts = [
        {"label": "Sales Order", "link_to": "Sales Order", "type": "DocType"},
        {"label": "Sales Person", "link_to": "Sales Person", "type": "DocType"},
        {"label": "Employee", "link_to": "Employee", "type": "DocType"},
        {"label": REPORT_NAME, "link_to": REPORT_NAME, "type": "Report"},
        {"label": TARGET_VARIANCE_REPORT, "link_to": TARGET_VARIANCE_REPORT, "type": "Report"},
        {"label": "Monthly Distribution", "link_to": "Monthly Distribution", "type": "DocType"},
        {"label": "Customer", "link_to": "Customer", "type": "DocType"},
    ]

    content = [
        {"id": "sales-karyawan-chart", "type": "chart", "data": {"chart_name": CHART_NAME, "col": 12}},
        {
            "id": "sales-karyawan-omzet",
            "type": "number_card",
            "data": {"number_card_name": NUMBER_CARDS["omzet"], "col": 4},
        },
        {
            "id": "sales-karyawan-orders",
            "type": "number_card",
            "data": {"number_card_name": NUMBER_CARDS["orders"], "col": 4},
        },
        {
            "id": "sales-karyawan-reps",
            "type": "number_card",
            "data": {"number_card_name": NUMBER_CARDS["active_reps"], "col": 4},
        },
        {
            "id": "sales-karyawan-header",
            "type": "header",
            "data": {"text": '<span class="h4"><b>Akses Cepat</b></span>', "col": 12},
        },
        {
            "id": "sales-karyawan-shortcut-order",
            "type": "shortcut",
            "data": {"shortcut_name": "Sales Order", "col": 3},
        },
        {
            "id": "sales-karyawan-shortcut-person",
            "type": "shortcut",
            "data": {"shortcut_name": "Sales Person", "col": 3},
        },
        {
            "id": "sales-karyawan-shortcut-employee",
            "type": "shortcut",
            "data": {"shortcut_name": "Employee", "col": 3},
        },
        {
            "id": "sales-karyawan-shortcut-report",
            "type": "shortcut",
            "data": {"shortcut_name": REPORT_NAME, "col": 3},
        },
        {
            "id": "sales-karyawan-shortcut-customer",
            "type": "shortcut",
            "data": {"shortcut_name": "Customer", "col": 3},
        },
        {
            "id": "sales-karyawan-shortcut-target-report",
            "type": "shortcut",
            "data": {"shortcut_name": TARGET_VARIANCE_REPORT, "col": 3},
        },
        {
            "id": "sales-karyawan-shortcut-distribution",
            "type": "shortcut",
            "data": {"shortcut_name": "Monthly Distribution", "col": 3},
        },
    ]

    values = {
        "doctype": "Workspace",
        "label": WORKSPACE_NAME,
        "title": WORKSPACE_NAME,
        "module": "Selling",
        "app": "erpnext",
        "icon": "sell",
        "public": 1,
        "is_hidden": 0,
        "hide_custom": 0,
        "parent_page": "",
        "sequence_id": 91,
        "content": json.dumps(content),
    }
    child_tables = {
        "charts": [{"label": CHART_NAME, "chart_name": CHART_NAME}],
        "number_cards": [
            {"label": NUMBER_CARDS["omzet"], "number_card_name": NUMBER_CARDS["omzet"]},
            {"label": NUMBER_CARDS["orders"], "number_card_name": NUMBER_CARDS["orders"]},
            {"label": NUMBER_CARDS["active_reps"], "number_card_name": NUMBER_CARDS["active_reps"]},
        ],
        "shortcuts": shortcuts,
        "links": [],
        "quick_lists": [],
        "custom_blocks": [],
    }
    return sync_doc("Workspace", {"label": WORKSPACE_NAME}, values, child_tables)


def ensure_workspace_sidebar():
    values = {
        "doctype": "Workspace Sidebar",
        "title": SIDEBAR_NAME,
        "header_icon": "sell",
        "module": "Selling",
        "app": "erpnext",
        "standard": 0,
    }
    child_tables = {
        "items": [
            {
                "label": "Home",
                "type": "Link",
                "link_type": "Workspace",
                "link_to": WORKSPACE_NAME,
                "icon": "home",
                "child": 0,
                "collapsible": 1,
                "keep_closed": 0,
                "show_arrow": 0,
                "indent": 0,
            },
            {
                "label": "Sales Ranking",
                "type": "Link",
                "link_type": "Report",
                "link_to": REPORT_NAME,
                "icon": "chart",
                "child": 0,
                "collapsible": 1,
                "keep_closed": 0,
                "show_arrow": 0,
                "indent": 0,
            },
            {
                "label": "Target Variance",
                "type": "Link",
                "link_type": "Report",
                "link_to": TARGET_VARIANCE_REPORT,
                "icon": "target",
                "child": 0,
                "collapsible": 1,
                "keep_closed": 0,
                "show_arrow": 0,
                "indent": 0,
            },
            {
                "label": "Sales Order",
                "type": "Link",
                "link_type": "DocType",
                "link_to": "Sales Order",
                "icon": "sell",
                "child": 0,
                "collapsible": 1,
                "keep_closed": 0,
                "show_arrow": 0,
                "indent": 0,
            },
            {
                "label": "Sales Person",
                "type": "Link",
                "link_type": "DocType",
                "link_to": "Sales Person",
                "icon": "user",
                "child": 0,
                "collapsible": 1,
                "keep_closed": 0,
                "show_arrow": 0,
                "indent": 0,
            },
            {
                "label": "Employee",
                "type": "Link",
                "link_type": "DocType",
                "link_to": "Employee",
                "icon": "people",
                "child": 0,
                "collapsible": 1,
                "keep_closed": 0,
                "show_arrow": 0,
                "indent": 0,
            },
            {
                "label": "Monthly Distribution",
                "type": "Link",
                "link_type": "DocType",
                "link_to": "Monthly Distribution",
                "icon": "calendar",
                "child": 0,
                "collapsible": 1,
                "keep_closed": 0,
                "show_arrow": 0,
                "indent": 0,
            },
        ]
    }
    return sync_doc("Workspace Sidebar", {"title": SIDEBAR_NAME}, values, child_tables)


def ensure_desktop_icon():
    values = {
        "doctype": "Desktop Icon",
        "label": DESKTOP_ICON_NAME,
        "link_type": "Workspace Sidebar",
        "link_to": SIDEBAR_NAME,
        "icon": "sell",
        "app": "erpnext",
        "standard": 0,
        "hidden": 0,
    }
    return sync_doc("Desktop Icon", {"label": DESKTOP_ICON_NAME}, values)


def preview_report():
    fiscal_year = get_current_fiscal_year()
    from_date = get_fiscal_year_start_date(fiscal_year)
    report = frappe.get_doc("Report", REPORT_NAME)
    columns, rows = report.get_data(
        filters={
            "company": COMPANY,
            "fiscal_year": fiscal_year,
            "from_date": from_date,
            "to_date": nowdate(),
        },
        user="Administrator",
    )
    top_row = rows[0] if rows else {}
    return {
        "columns": [column.fieldname for column in columns],
        "row_count": len(rows),
        "top_row": top_row,
    }


def run():
    frappe.set_user("Administrator")
    fiscal_year = get_current_fiscal_year()
    fiscal_year_start_date = get_fiscal_year_start_date(fiscal_year)

    employees = {}
    sales_people = {}

    for row in EMPLOYEES:
        employee = ensure_employee(row)
        sales_person = ensure_sales_person(employee, row["employee_name"])
        employees[row["employee_name"]] = employee
        sales_people[row["employee_name"]] = sales_person

    distribution = ensure_monthly_distribution(fiscal_year)
    ensure_sales_person_targets(sales_people, fiscal_year, distribution.name)

    sales_orders = [create_sales_order(order, sales_people) for order in SALES_ORDERS]

    ensure_report(fiscal_year, fiscal_year_start_date)
    ensure_chart(fiscal_year)
    ensure_number_cards()
    ensure_workspace()
    ensure_workspace_sidebar()
    ensure_desktop_icon()

    frappe.clear_cache()
    frappe.db.commit()

    report_preview = preview_report()

    summary = {
        "fiscal_year": fiscal_year,
        "monthly_distribution": distribution.name,
        "employees": sorted(employees.keys()),
        "sales_people": sorted(sales_people.keys()),
        "sales_orders": [doc.name for doc in sales_orders],
        "workspace": WORKSPACE_NAME,
        "report": REPORT_NAME,
        "chart": CHART_NAME,
        "report_preview": report_preview,
    }
    print(json.dumps(summary, indent=2, default=str))
    return summary
