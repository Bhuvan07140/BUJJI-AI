
from tools.system_tools import (
    open_application,
    get_battery,
    get_system_status,
    get_datetime
)

from tools.file_tools import (
    find_files,
    open_file,
    read_document
)


def make_tool(
    name,
    description,
    properties=None,
    required=None
):

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties or {},
                "required": required or [],
                "additionalProperties": False
            }
        }
    }


TOOLS = [

    make_tool(
        "open_application",
        "Launch a supported Windows application.",
        {
            "name": {
                "type": "string",
                "enum": [
                    "calculator", "notepad",
                    "paint", "file explorer",
                    "task manager", "chrome",
                    "edge", "firefox"
                ]
            }
        },
        ["name"]
    ),

    make_tool(
        "get_battery",
        "Retrieve actual laptop battery information."
    ),

    make_tool(
        "get_system_status",
        "Retrieve current CPU and RAM information."
    ),

    make_tool(
        "get_datetime",
        "Retrieve actual local date and time."
    ),

    make_tool(
        "find_files",
        (
            "Find files by filename keywords, extension "
            "and location. Results include file IDs and "
            "timestamps. Results are sorted by modification "
            "time, not verified download time."
        ),
        {
            "query": {"type": "string"},
            "extension": {"type": "string"},
            "location": {
                "type": "string",
                "enum": [
                    "downloads", "documents",
                    "desktop", "all"
                ]
            },
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 20
            }
        }
    ),

    make_tool(
        "open_file",
        (
            "Open a discovered file in its default "
            "Windows application using its file ID."
        ),
        {
            "file_id": {"type": "string"}
        },
        ["file_id"]
    ),

    make_tool(
        "read_document",
        (
            "Read actual PDF, DOCX, TXT, MD or CSV content. "
            "For PDFs, retrieve page batches and inspect "
            "total_pages, last_page_read and truncation. "
            "Never claim full-document reading unless "
            "all pages have been retrieved."
        ),
        {
            "file_id": {"type": "string"},
            "start_page": {
                "type": "integer",
                "minimum": 1
            },
            "max_pages": {
                "type": "integer",
                "minimum": 1,
                "maximum": 10
            }
        },
        ["file_id"]
    )
]


FUNCTIONS = {
    "open_application": open_application,
    "get_battery": get_battery,
    "get_system_status": get_system_status,
    "get_datetime": get_datetime,
    "find_files": find_files,
    "open_file": open_file,
    "read_document": read_document
}


SCHEMAS = {
    tool["function"]["name"]:
        tool["function"]["parameters"]
    for tool in TOOLS
}


def execute_tool(name, arguments):

    function = FUNCTIONS.get(name)

    if function is None:

        return {
            "success": False,
            "error": "Unknown or unauthorized tool."
        }

    if not isinstance(arguments, dict):

        return {
            "success": False,
            "error": "Invalid arguments."
        }

    schema = SCHEMAS[name]

    properties = schema["properties"]
    required = schema["required"]

    try:

        if set(arguments) - set(properties):
            raise ValueError("Unexpected arguments.")

        if not all(
            key in arguments for key in required
        ):
            raise ValueError("Missing required arguments.")

        for key, value in arguments.items():

            rule = properties[key]

            if rule["type"] == "string":

                if not isinstance(value, str):
                    raise ValueError("Invalid string.")

                if len(value) > 500:
                    raise ValueError("Argument too long.")

            elif rule["type"] == "integer":

                if type(value) is not int:
                    raise ValueError("Invalid integer.")

                if value < rule.get("minimum", value):
                    raise ValueError("Value too small.")

                if value > rule.get("maximum", value):
                    raise ValueError("Value too large.")

            if "enum" in rule:

                if value not in rule["enum"]:
                    raise ValueError("Unsupported value.")

        # Document contents will be returned to
        # the Groq agent for analysis.
        # Require explicit local approval.

        if name == "read_document":

            print(
                "\n[PRIVACY] Document text will "
                "be extracted for document analysis."
            )

            approval = input(
                "Allow document analysis? [y/N]: "
            ).strip().lower()

            if approval != "y":

                return {
                    "success": False,
                    "error": "Document analysis not approved."
                }

        print(f"[TOOL] {name}")

        return function(**arguments)

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }



# BUJJI DESKTOP INTEGRATION

from tools.desktop_tools import (
    list_windows,
    get_active_window,
    focus_window,
    inspect_window,
    click_control,
    type_text
)

DESKTOP_TOOLS = [
    make_tool(
        "list_windows",
        "List currently open Windows applications."
    ),

    make_tool(
        "get_active_window",
        "Identify the current foreground window."
    ),

    make_tool(
        "focus_window",
        "Bring an existing application window forward.",
        {
            "query": {"type": "string"}
        },
        ["query"]
    ),

    make_tool(
        "inspect_window",
        "Inspect accessible interface elements.",
        {
            "query": {"type": "string"},
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 50
            }
        },
        ["query"]
    ),

    make_tool(
        "click_control",
        "Invoke a named Calculator button.",
        {
            "query": {
                "type": "string",
                "enum": ["calculator"]
            },
            "control_name": {
                "type": "string"
            }
        },
        ["query", "control_name"]
    ),

    make_tool(
        "type_text",
        "Write text into an empty Notepad document.",
        {
            "query": {
                "type": "string",
                "enum": ["notepad"]
            },
            "text": {"type": "string"}
        },
        ["query", "text"]
    )
]

TOOLS.extend(DESKTOP_TOOLS)

FUNCTIONS.update({
    "list_windows": list_windows,
    "get_active_window": get_active_window,
    "focus_window": focus_window,
    "inspect_window": inspect_window,
    "click_control": click_control,
    "type_text": type_text
})

SCHEMAS.update({
    tool["function"]["name"]:
        tool["function"]["parameters"]
    for tool in DESKTOP_TOOLS
})


# AUTONOMOUS CALCULATOR

from tools.autonomous_calculator import calculate_in_app

CALCULATOR_TOOL = make_tool(
    "calculate_in_app",
    (
        "Perform a complete arithmetic calculation "
        "using Windows Calculator and verify its result. "
        "Supports two numbers and one operator."
    ),
    {
        "expression": {
            "type": "string",
            "description": (
                "Arithmetic expression such as "
                "125*48, 256+789 or 144/12."
            )
        }
    },
    ["expression"]
)

TOOLS.append(CALCULATOR_TOOL)

FUNCTIONS["calculate_in_app"] = calculate_in_app

SCHEMAS["calculate_in_app"] = (
    CALCULATOR_TOOL["function"]["parameters"]
)


# UNIVERSAL APPLICATION INTELLIGENCE

from tools.application_tools import (
    list_installed_apps,
    search_applications,
    launch_discovered_app
)

APPLICATION_TOOLS = [
    make_tool(
        "list_installed_apps",
        "List applications registered in Windows Start.",
        {
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 100
            }
        }
    ),

    make_tool(
        "search_applications",
        "Discover installed applications by name.",
        {
            "query": {"type": "string"},
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 10
            }
        },
        ["query"]
    ),

    make_tool(
        "launch_discovered_app",
        "Launch an application using its discovered name.",
        {
            "query": {"type": "string"}
        },
        ["query"]
    )
]

TOOLS.extend(APPLICATION_TOOLS)

FUNCTIONS.update({
    "list_installed_apps": list_installed_apps,
    "search_applications": search_applications,
    "launch_discovered_app": launch_discovered_app
})

SCHEMAS.update({
    tool["function"]["name"]:
        tool["function"]["parameters"]
    for tool in APPLICATION_TOOLS
})


# BUJJI BROWSER INTEGRATION

from tools.browser_tools import (
    open_website,
    internet_search,
    youtube_search,
    read_webpage,
    website_links,
    close_browser
)

BROWSER_TOOLS = [
    make_tool(
        "open_website",
        "Navigate to an HTTP or HTTPS website.",
        {"url": {"type": "string"}},
        ["url"]
    ),

    make_tool(
        "internet_search",
        "Search the internet and retrieve real result links.",
        {"query": {"type": "string"}},
        ["query"]
    ),

    make_tool(
        "youtube_search",
        "Search YouTube for videos.",
        {"query": {"type": "string"}},
        ["query"]
    ),

    make_tool(
        "read_webpage",
        "Extract text from the current browser page.",
        {
            "max_chars": {
                "type": "integer",
                "minimum": 500,
                "maximum": 20000
            }
        }
    ),

    make_tool(
        "website_links",
        "Retrieve links from the current webpage.",
        {
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 30
            }
        }
    ),

    make_tool(
        "close_browser",
        "Close Bujji's automation browser."
    )
]

TOOLS.extend(BROWSER_TOOLS)

FUNCTIONS.update({
    "open_website": open_website,
    "internet_search": internet_search,
    "youtube_search": youtube_search,
    "read_webpage": read_webpage,
    "website_links": website_links,
    "close_browser": close_browser
})

SCHEMAS.update({
    tool["function"]["name"]:
        tool["function"]["parameters"]
    for tool in BROWSER_TOOLS
})
