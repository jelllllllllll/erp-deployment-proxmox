import csv
import os

import frappe


BASE_DIR = "/tmp/alat-kesehatan-import"
COMPANY_NAME = "PT Budi Medika Nusantara"
COMPANY_ABBR = "BMN"

COUNTERS = {}


def bump(key, created):
    bucket = COUNTERS.setdefault(key, {"created": 0, "updated": 0})
    bucket["created" if created else "updated"] += 1


def as_int(value):
    if value in (None, ""):
        return None
    return int(value)


def as_float(value):
    if value in (None, ""):
        return None
    return float(value)


def normalize_row(row):
    cleaned = {}
    for key, value in row.items():
        if value is None:
            continue
        cleaned[key] = value.strip() if isinstance(value, str) else value
    return cleaned


def set_if_changed(doc, data):
    changed = False
    for fieldname, value in data.items():
        if doc.get(fieldname) != value:
            doc.set(fieldname, value)
            changed = True
    return changed


def save_doc(doc, is_new):
    if is_new:
        doc.insert(ignore_permissions=True)
    else:
        doc.save(ignore_permissions=True)


def ensure_country(country_name):
    if frappe.db.exists("Country", country_name):
        return

    doc = frappe.get_doc({"doctype": "Country", "country_name": country_name})
    doc.insert(ignore_permissions=True)
    bump("Country", True)


def ensure_uom(uom_name):
    if frappe.db.exists("UOM", uom_name):
        return

    doc = frappe.get_doc({"doctype": "UOM", "uom_name": uom_name, "enabled": 1})
    doc.insert(ignore_permissions=True)
    bump("UOM", True)


def ensure_company():
    if frappe.db.exists("Company", COMPANY_NAME):
        print(f"Company already exists: {COMPANY_NAME}")
        return frappe.get_doc("Company", COMPANY_NAME)

    doc = frappe.get_doc(
        {
            "doctype": "Company",
            "company_name": COMPANY_NAME,
            "abbr": COMPANY_ABBR,
            "default_currency": "IDR",
            "country": "Indonesia",
            "create_chart_of_accounts_based_on": "Standard Template",
            "chart_of_accounts": "Standard",
            "valuation_method": "FIFO",
            "enable_perpetual_inventory": 1,
        }
    )
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    frappe.clear_cache()
    bump("Company", True)
    print(f"Created company: {COMPANY_NAME}")
    return frappe.get_doc("Company", COMPANY_NAME)


def set_global_defaults():
    frappe.db.set_single_value("Global Defaults", "default_company", COMPANY_NAME)
    frappe.db.set_single_value("Global Defaults", "default_currency", "IDR")
    frappe.db.commit()


def import_tree_doctype(csv_name, doctype, key_field, filters_fn=None, converters=None):
    path = os.path.join(BASE_DIR, csv_name)
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            row = normalize_row(row)
            data = {k: v for k, v in row.items() if v != ""}

            if converters:
                for fieldname, converter in converters.items():
                    if fieldname in data:
                        data[fieldname] = converter(data[fieldname])

            filters = filters_fn(data) if filters_fn else {key_field: data[key_field]}
            name = frappe.db.exists(doctype, filters)
            is_new = not bool(name)
            doc = frappe.new_doc(doctype) if is_new else frappe.get_doc(doctype, name)

            changed = set_if_changed(doc, data)
            if is_new or changed:
                save_doc(doc, is_new)
                bump(doctype, is_new)

    frappe.db.commit()


def import_simple_doctype(csv_name, doctype, filters_fn, converters=None, postprocess=None):
    path = os.path.join(BASE_DIR, csv_name)
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            row = normalize_row(row)
            data = {k: v for k, v in row.items() if v != ""}

            if converters:
                for fieldname, converter in converters.items():
                    if fieldname in data:
                        data[fieldname] = converter(data[fieldname])

            name = frappe.db.exists(doctype, filters_fn(data))
            is_new = not bool(name)
            doc = frappe.new_doc(doctype) if is_new else frappe.get_doc(doctype, name)

            changed = set_if_changed(doc, data)
            if postprocess:
                changed = postprocess(doc, data) or changed

            if is_new or changed:
                save_doc(doc, is_new)
                bump(doctype, is_new)

    frappe.db.commit()


def ensure_item_stock_uom_row(doc, _data):
    stock_uom = doc.stock_uom
    if not stock_uom:
        return False

    if any(row.uom == stock_uom for row in doc.uoms):
        return False

    doc.append("uoms", {"uom": stock_uom, "conversion_factor": 1})
    return True


def import_item_prices():
    path = os.path.join(BASE_DIR, "11_item_price.csv")
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            row = normalize_row(row)
            data = {k: v for k, v in row.items() if v != ""}
            data["price_list_rate"] = as_float(data["price_list_rate"])

            filters = {
                "item_code": data["item_code"],
                "price_list": data["price_list"],
                "uom": data["uom"],
                "supplier": data.get("supplier", ""),
                "customer": data.get("customer", ""),
            }

            existing = frappe.db.get_value(
                "Item Price",
                filters,
                "name",
            )
            is_new = not bool(existing)
            doc = frappe.new_doc("Item Price") if is_new else frappe.get_doc("Item Price", existing)
            changed = set_if_changed(doc, data)

            if is_new or changed:
                save_doc(doc, is_new)
                bump("Item Price", is_new)

    frappe.db.commit()


def print_summary():
    print("\n=== Import Summary ===")
    for key in sorted(COUNTERS):
        stats = COUNTERS[key]
        print(f"{key}: created={stats['created']}, updated={stats['updated']}")

    checks = {
        "company": frappe.db.count("Company", {"name": COMPANY_NAME}),
        "supplier": frappe.db.count(
            "Supplier",
            {"supplier_name": ("in", ["PT Sinar Diagnostik", "PT Medis Prima Consumable", "PT Sarana Lab Nusantara"])},
        ),
        "customer": frappe.db.count(
            "Customer",
            {
                "customer_name": (
                    "in",
                    [
                        "RS Sehat Sentosa",
                        "Klinik Budi Husada",
                        "Laboratorium CekLab",
                        "PT Mitra Distribusi Medika",
                    ],
                )
            },
        ),
        "warehouse": frappe.db.count("Warehouse", {"company": COMPANY_NAME}),
        "cost_center": frappe.db.count("Cost Center", {"company": COMPANY_NAME}),
        "item": frappe.db.count("Item", {"item_code": ("like", "ALKES-%")}),
        "item_price": frappe.db.count("Item Price", {"item_code": ("like", "ALKES-%")}),
    }

    print("\n=== Verification ===")
    for key, value in checks.items():
        print(f"{key}: {value}")


ensure_country("Indonesia")
for uom_name in ["Unit", "Pcs", "Box", "Jerigen"]:
    ensure_uom(uom_name)

ensure_company()
set_global_defaults()

import_tree_doctype(
    "01_item_group.csv",
    "Item Group",
    "item_group_name",
    converters={"is_group": as_int},
)
import_tree_doctype(
    "02_supplier_group.csv",
    "Supplier Group",
    "supplier_group_name",
    converters={"is_group": as_int},
)
import_tree_doctype(
    "03_customer_group.csv",
    "Customer Group",
    "customer_group_name",
    converters={"is_group": as_int},
)
import_tree_doctype(
    "04_territory.csv",
    "Territory",
    "territory_name",
    converters={"is_group": as_int},
)
import_simple_doctype(
    "05_price_list.csv",
    "Price List",
    lambda data: {"price_list_name": data["price_list_name"]},
    converters={
        "buying": as_int,
        "selling": as_int,
        "enabled": as_int,
        "price_not_uom_dependent": as_int,
    },
)
import_simple_doctype(
    "06_supplier.csv",
    "Supplier",
    lambda data: {"supplier_name": data["supplier_name"]},
)
import_simple_doctype(
    "07_customer.csv",
    "Customer",
    lambda data: {"customer_name": data["customer_name"]},
)
import_tree_doctype(
    "08_cost_center.csv",
    "Cost Center",
    "cost_center_name",
    filters_fn=lambda data: {"cost_center_name": data["cost_center_name"], "company": data["company"]},
    converters={"is_group": as_int, "disabled": as_int},
)
import_tree_doctype(
    "09_warehouse.csv",
    "Warehouse",
    "warehouse_name",
    filters_fn=lambda data: {"warehouse_name": data["warehouse_name"], "company": data["company"]},
    converters={"is_group": as_int, "is_rejected_warehouse": as_int},
)
import_simple_doctype(
    "10_item.csv",
    "Item",
    lambda data: {"item_code": data["item_code"]},
    converters={
        "is_stock_item": as_int,
        "is_purchase_item": as_int,
        "is_sales_item": as_int,
        "standard_rate": as_float,
        "has_batch_no": as_int,
        "create_new_batch": as_int,
        "has_expiry_date": as_int,
        "shelf_life_in_days": as_int,
        "has_serial_no": as_int,
        "inspection_required_before_purchase": as_int,
        "inspection_required_before_delivery": as_int,
    },
    postprocess=ensure_item_stock_uom_row,
)
import_item_prices()
print_summary()
frappe.db.commit()
