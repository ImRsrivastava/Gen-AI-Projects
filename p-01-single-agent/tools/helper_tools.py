from langchain_core.tools import tool
from datetime import datetime
from zoneinfo import  ZoneInfo

@tool
def calculate_expression (expression: str)  ->  str:
    """
        Evaluate a basic arithmetic math expression safely.
        Use this tool whenever the user asks for calculations such as addition, subtraction, multiplication, division, or percentages.
        Args:
            expression: A valid math expression string using digits and +, -, *, /, (, ), %.
                        Example: '(1250 * 0.18) + 1250'
    """
    allowed_chars = set("0123456789+-*/().% ")
    if not set(expression).issubset(allowed_chars):
        return "Error: Expression contains unsupported characters."

    try:
        # Replace percantage sign like '18%' with (18/100) if needed, or keep standard math
        sanitized = expression.replace("%", "/100")
        result = eval(sanitized, {"__builtins__": None}, {})
        return f"{result}"
    except Exception as exc:
        return f"Error evaluating expression: {exc}"


@tool
def get_current_datetime (timezone: str = "Asia/Kolkata")   ->  str:
    """
        Get the current date, day of the week and time for the give IANA timezone.
        Use this tool, when the user asks fot today's date, current time or day.
        Args:
            timezone: Valid IANA timezone name (default: 'Asia/Kolkata').
    """
    try:
        now = datetime.now(ZoneInfo(timezone))
        return now.strftime("%A, %d %B %Y, %I:%M %p (%Z)")
    except Exception as exc:
        return f"Error fetching time for timezone '{timezone}': {exc}"


@tool
def lookup_mock_expense_policy(category: str) -> str:
    """
        Look up company reimbursement limits and rules for a given expense category.
        Supported categories: 'travel', 'meals', 'internet', 'books'.
        Args:
            category: Expense category name in lowercase.
    """
    policies = {
        "travel": "Up to INR 3,500/day for intercity cab/train with valid receipt.",
        "meals": "Up to INR 600/day during client visits or outstation travel.",
        "internet": "Up to INR 1,200/month for home broadband reimbursement.",
        "books": "Up to INR 4,000/year for technical books or courses with approval.",
    }
    key = category.strip().lower()
    if key in policies:
        return f"Policy for '{key}': {policies[key]}"
    return (
        f"No policy found for '{category}'. "
        f"Available categories: {', '.join(policies.keys())}."
    )