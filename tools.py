"""
tools.py - Session 1: the tool registry.

A tool is a normal Python function that the agent may ask us to run. The LLM cannot run
code; it can only write a request such as

    {"tool": "calculator", "args": {"expression": "50 * 3"}}

The registry (TOOLS) lists every tool with a description and its arguments, so we can
  1. tell the LLM which tools exist   -> describe_tools()
  2. check each request before running it -> validate_call()
  3. run it                           -> run_tool()

Tools here: search_docs (Session 3 as a tool), calculator and get_deadline. The shared
conversation loop lives in agent.py and calls the registry helpers defined here.
"""
import ast
import csv
import json
import math
import operator
import re
from datetime import date, datetime

import answer
import config
import rag


# ---------------------------------------------------------------- tool 1: document search
def search_docs(query):
    """Search the documents (the index from Session 3) and return the best chunks, labelled."""
    hits = [hit for hit in rag.search(rag.get_store(), query) if hit["score"] >= config.MIN_SCORE]
    if not hits:
        return "No matching documents."
    return answer.format_sources(hits)


# ---------------------------------------------------------------- tool 2: calculator
OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}


def calculator(expression):
    """Work out an arithmetic expression such as '12 * (3 + 4)'.
    We never use eval(): it would let the LLM run any Python code it likes."""

    def evaluate(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("exponent too large")
            return OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](evaluate(node.operand))
        raise ValueError(f"'{ast.unparse(node)}' is not allowed; use numbers and + - * / ** ( )")

    result = evaluate(ast.parse(expression, mode="eval").body)
    return round(result, 6) if isinstance(result, float) else result


# ---------------------------------------------------------------- tool 3: deadline lookup
def load_deadlines():
    """Read data/deadlines.csv (config.DEADLINES_FILE): {name: row}, each row with 'date' and 'note'."""
    with open(config.DEADLINES_FILE, encoding="utf-8") as f:
        return {row["name"]: row for row in csv.DictReader(f)}


def find_deadline(name, deadlines):
    """The deadline called `name`, ignoring upper/lower case ("final exams begin" finds
    "Final exams begin"), or None if there is none."""
    for known in deadlines:
        if known.lower() == name.strip().lower():
            return known
    return None


def parse_date(text):
    """Read a date written as YYYY-MM-DD, e.g. 2026-11-26."""
    return datetime.strptime(text, "%Y-%m-%d").date()


def get_deadline(name):
    """Find a deadline by name and say how many days are left."""
    deadlines = load_deadlines()
    found = find_deadline(name, deadlines)
    if found is None:
        return f"No deadline called '{name}'."
    row = deadlines[found]
    try:
        day = parse_date(row["date"])
    except ValueError:
        return f"The date of '{found}' in deadlines.csv is not a valid YYYY-MM-DD date."
    days_left = (day - date.today()).days
    note = f" {row['note']}." if row.get("note") else ""
    return f"{row['name']}: {day:%A %d %B %Y} ({days_left} days from today).{note}"


def calculate_print_cost(weight_g, spool_weight_g, spool_price,
                         print_hours=None, average_watts=None, electricity_price_per_kwh=None,
                         printer=None, material=None):
    """Calculate filament cost and, when supplied, estimated electricity cost."""
    values = (weight_g, spool_weight_g, spool_price)
    if any(not math.isfinite(value) for value in values):
        raise ValueError("Values must be finite numbers.")
    if weight_g < 0 or spool_price < 0 or spool_weight_g <= 0:
        raise ValueError("Weight and price cannot be negative; spool weight must be greater than zero.")
    filament_cost = weight_g / spool_weight_g * spool_price
    electricity_inputs = (print_hours, average_watts, electricity_price_per_kwh, printer, material)
    if all(value is None for value in electricity_inputs):
        return (f"Filament cost: {filament_cost:.2f} (in the same currency as spool_price). "
                "Electricity, waste, and other costs are not included.")
    price_note = ""
    if electricity_price_per_kwh is None and print_hours is not None:
        electricity_price_per_kwh = 0.21 if date.today() >= date(2027, 1, 1) else 0.18
        price_note = (f" Assumed Saudi residential first-tier electricity rate: {electricity_price_per_kwh:.2f} "
                      "SAR/kWh, excluding VAT and fixed charges. Actual tariff depends on consumption and customer category; "
                      "provide your own rate to change the estimate.")
    estimate_note = ""
    if average_watts is None and printer and material:
        name = " ".join(printer.lower().replace("-", " ").split())
        if name in ("a1", "a1 combo", "bambu a1", "bambu lab a1", "bambu lab a1 combo", "bambu a1 combo") and material.strip().upper() == "PLA":
            average_watts = 95
            estimate_note = (" Estimated 95 W for A1 printing PLA at 220 V, reported in a community post "
                             "quoting Bambu Lab documentation: https://forum.bambulab.com/t/power-consumption-for-a1-printer/92095/14")
        else:
            raise ValueError("No average power estimate is available for this printer and material; provide average_watts.")
    if any(value is None for value in (print_hours, average_watts, electricity_price_per_kwh)):
        raise ValueError("To estimate electricity cost, provide print_hours, average_watts, and electricity_price_per_kwh.")
    if any(not math.isfinite(value) or value < 0 for value in (print_hours, average_watts, electricity_price_per_kwh)):
        raise ValueError("Electricity inputs must be finite, nonnegative numbers.")
    energy_kwh = print_hours * average_watts / 1000
    electricity_cost = energy_kwh * electricity_price_per_kwh
    total = filament_cost + electricity_cost
    return (f"Filament cost: {filament_cost:.2f}; estimated electricity: {energy_kwh:.3f} kWh, "
            f"cost {electricity_cost:.2f}; total: {total:.2f} in the same currency as the inputs. "
            "Waste and other costs are not included." + price_note + estimate_note)


def calculate_profit(total_cost, sale_price):
    """Calculate profit and profit margin from total cost and sale price."""
    if not math.isfinite(total_cost) or not math.isfinite(sale_price):
        raise ValueError("Values must be finite numbers.")
    if total_cost < 0 or sale_price <= 0:
        raise ValueError("Total cost must be nonnegative and sale price must be greater than zero.")
    profit = sale_price - total_cost
    margin = profit / sale_price * 100
    return f"Profit: {profit:.2f}; profit margin: {margin:.2f}%. Values use the same currency as the inputs."


def calculate_production(quantity, weight_per_part_g, hours_per_part, spool_price, spool_weight_g, sale_price):
    """Estimate a production run assuming sequential, identical prints and no waste."""
    values = (weight_per_part_g, hours_per_part, spool_price, spool_weight_g, sale_price)
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("quantity must be a positive whole number.")
    if any(not math.isfinite(value) or value < 0 for value in values) or spool_weight_g == 0:
        raise ValueError("Values must be finite and nonnegative; spool weight must be greater than zero.")
    total_weight = quantity * weight_per_part_g
    hours = quantity * hours_per_part
    material_cost = total_weight / spool_weight_g * spool_price
    revenue = quantity * sale_price
    profit = revenue - material_cost
    if any(not math.isfinite(value) for value in (total_weight, hours, material_cost, revenue, profit)):
        raise ValueError("The supplied values produce numbers that are too large.")
    return {
        "quantity": quantity,
        "filament_g": round(total_weight, 3),
        "spools_required": math.ceil(total_weight / spool_weight_g),
        "production_hours": round(hours, 3),
        "material_cost": round(material_cost, 2),
        "revenue": round(revenue, 2),
        "estimated_profit": round(profit, 2),
        "currency": "same currency as input prices",
        "assumptions": "Sequential identical prints; no waste, electricity, labor, fees, or other costs. Spool count assumes full spools.",
    }


def diagnose_print_issue(printer, material, issue):
    """Retrieve general troubleshooting passages and return possible evidence, not a diagnosis."""
    if not all(value.strip() for value in (printer, material, issue)):
        raise ValueError("Provide a printer, material and issue.")
    topics = (
        (r"stringing|oozing|hairy|خيوط|تنسيل", "stringing"),
        (r"warping|warp|lifting corners|التواء|انحناء", "warping"),
        (r"adhesion|not stick|not adher|first layer|الطبقة الأولى|التصاق", "adhesion"),
        (r"under[- ]extrusion|underextrusion|weak extrusion|نقص البثق", "under-extrusion"),
        (r"layer shift|shifting layers|shifted layers|انزياح الطبقات", "layer shifting"),
    )
    topic = next((name for pattern, name in topics if re.search(pattern, issue.lower())), None)
    if topic is None:
        return {"status": "unknown", "message": "No relevant troubleshooting evidence found. Ask for more detail.", "sources": []}
    store = rag.get_store()
    hits = rag.search(store, f"3D printing {topic} troubleshooting causes and checks", k=len(store["chunks"]))
    hits = [hit for hit in hits if hit["source"] == "print_troubleshooting.md"
            and topic in hit["text"].lower()][:config.TOP_K]
    if not hits:
        return {"status": "unknown", "message": "No relevant troubleshooting evidence found. Ask for more detail.", "sources": []}
    return {"status": "possible_causes", "printer": printer, "material": material, "issue": issue,
            "message": "General guidance only. These are possible causes; the printer-specific cause is not confirmed.",
            "sources": [{"id": hit["id"], "text": hit["text"]} for hit in hits]}


def check_material_compatibility(printer, material):
    """Return documented general material ratings for supported printer models."""
    printer_name = " ".join(printer.lower().replace("-", " ").split())
    material_name = material.strip().upper()
    if printer_name in ("a1", "a1 combo", "bambu a1", "bambu lab a1", "bambu lab a1 combo", "bambu a1 combo"):
        ratings = {"PLA": "ideal", "PETG": "ideal", "ABS": "not recommended"}
        source = "https://cdn1.bambulab.com/documentation/quick-start-b5f1a684f77/A1%20Combo%20Quick%20Start_V0%28EN%29.pdf#page=30"
        model = "Bambu Lab A1 Combo"
    elif printer_name in ("k1c", "creality k1c"):
        ratings = {"PLA": "listed as supported", "PETG": "listed as supported", "ABS": "listed as supported"}
        source = "https://cdn.creality.com/ow/official/8d7f37c1-06b3-481a-a051-c0369ffdacb8.pdf#page=5"
        model = "Creality K1C"
    else:
        return "No documented compatibility information is available for this printer."
    if material_name not in ratings:
        return f"No documented compatibility information is available for {material} on {model}."
    return f"{model}: {material_name} is {ratings[material_name]}. Manufacturer source: {source}"


# ---------------------------------------------------------------- the registry
TOOLS = {
    "search_docs": {
        "function": search_docs,
        "description": "Search the documents. Returns the most relevant passages, each labelled with its source.",
        "args": {"query": str},
    },
    "calculator": {
        "function": calculator,
        "description": "Work out an arithmetic expression, e.g. '12 * (3 + 4)'.",
        "args": {"expression": str},
    },
    "get_deadline": {
        "function": get_deadline,
        "description": "Look up the date of a named deadline or event, and how many days are left.",
        "args": {"name": str},
    },
    "calculate_print_cost": {
        "function": calculate_print_cost,
        "description": "Calculate filament cost. For electricity include print_hours and measured average_watts, or printer and material for an available preset. If omitted, electricity price defaults to an assumed Saudi residential first-tier rate in SAR, excluding VAT and fixed charges; disclose the assumption and use only when spool_price is in SAR. For other currencies ask for electricity_price_per_kwh. A1 PLA at 220 V has a 95 W estimate; other combinations need average_watts. Waste is excluded.",
        "args": {"weight_g": float, "spool_weight_g": float, "spool_price": float},
        "optional_args": {"print_hours": float, "average_watts": float, "electricity_price_per_kwh": float, "printer": str, "material": str},
    },
    "calculate_profit": {
        "function": calculate_profit,
        "description": "Calculate profit and profit margin from total cost and sale price. Ask for both values in the same currency.",
        "args": {"total_cost": float, "sale_price": float},
    },
    "check_material_compatibility": {
        "function": check_material_compatibility,
        "description": "Look up documented general PLA, PETG or ABS compatibility for Bambu Lab A1 Combo or Creality K1C. Returns the manufacturer source.",
        "args": {"printer": str, "material": str},
    },
    "calculate_production": {
        "function": calculate_production,
        "description": "Estimate material, spools, sequential production time, material cost, revenue and profit for identical parts. Excludes waste, electricity and other costs. Ask for missing inputs. All prices must use the same currency.",
        "args": {"quantity": int, "weight_per_part_g": float, "hours_per_part": float, "spool_price": float, "spool_weight_g": float, "sale_price": float},
    },
    "diagnose_print_issue": {
        "function": diagnose_print_issue,
        "description": "Retrieve cited general troubleshooting guidance for an issue. Provide printer, material and issue (English search terms if needed). Explain possible causes, avoid a definite diagnosis, and cite returned chunk ids.",
        "args": {"printer": str, "material": str, "issue": str},
    },
}


def describe_registry(registry):
    """Describe any registry with the standard tool metadata shape."""
    lines = []
    for name, tool in registry.items():
        required = [f"{arg}: {kind.__name__}" for arg, kind in tool["args"].items()]
        optional = [f"{arg}: {kind.__name__} (optional)" for arg, kind in tool.get("optional_args", {}).items()]
        args = ", ".join(required + optional)
        lines.append(f"- {name}({args}): {tool['description']}")
    return "\n".join(lines)


def describe_tools():
    """Describe the Q&A agent's tools for its system prompt."""
    return describe_registry(TOOLS)


def validate_call(call):
    if not isinstance(call, dict):
        return "Tool call must be a JSON object."

    name = call.get("tool")
    if not isinstance(name, str) or name not in TOOLS:
        return f"Unknown tool: {name!r}."

    args = call.get("args")
    if not isinstance(args, dict):
        return "'args' must be a JSON object."

    expected = TOOLS[name]["args"]
    optional = TOOLS[name].get("optional_args", {})

    for arg, expected_type in expected.items():
        if arg not in args:
            return f"Missing required argument: {arg}."

    for arg, expected_type in {**expected, **optional}.items():
        if arg not in args:
            continue
        if expected_type is float and type(args[arg]) in (int, float):
            continue
        if not isinstance(args[arg], expected_type) or isinstance(args[arg], bool):
            return f"Argument '{arg}' must be {expected_type.__name__}."

    for arg in args:
        if arg not in expected and arg not in optional:
            return f"Unexpected argument: {arg}."

    return None

def run_tool(call):
    """Run one (already validated) tool call. Errors inside the tool come back as text,
    so the agent can read them instead of crashing."""
    tool = TOOLS[call["tool"]]
    try:
        output = tool["function"](**call["args"])
        return json.dumps(output, ensure_ascii=False, allow_nan=False) if isinstance(output, dict) else str(output)
    except Exception as e:
        return f"Error from {call['tool']}: {e}"
