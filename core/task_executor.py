
from core.tool_registry import TOOLS, execute_tool


SCHEMAS = {
    tool["function"]["name"]:
        tool["function"]["parameters"]
    for tool in TOOLS
}


class TaskExecutor:

    def __init__(self):
        self.last_files = []
        self.selected_file = None

    def normalize_arguments(self, name, arguments):

        if name not in SCHEMAS:
            raise ValueError("Unknown tool.")

        if not isinstance(arguments, dict):
            raise ValueError("Invalid arguments.")

        arguments = arguments.copy()
        schema = SCHEMAS[name]

        for key, value in arguments.items():

            rule = schema["properties"].get(key)

            if rule is None:
                raise ValueError(f"Unexpected parameter: {key}")

            if rule["type"] == "integer":
                if isinstance(value, str) and value.strip().isdigit():
                    arguments[key] = int(value.strip())

            elif rule["type"] == "string":
                if isinstance(value, str):
                    arguments[key] = value.strip()

                    if "enum" in rule:
                        arguments[key] = value.strip().lower()

        return arguments

    def resolve_reference(self, value):

        if value == "$latest_file":

            if not self.last_files:
                raise ValueError("No discovered files available.")

            return self.last_files[0]["file_id"]

        if value == "$selected_file":

            if not self.selected_file:
                raise ValueError("No file has been selected.")

            return self.selected_file

        return value

    def run_action(self, action):

        name = action.get("tool")
        arguments = action.get("arguments", {})

        try:

            arguments = self.normalize_arguments(
                name, arguments
            )

            if "file_id" in arguments:

                arguments["file_id"] = self.resolve_reference(
                    arguments["file_id"]
                )

            if name == "find_files":
                self.last_files = []

            result = execute_tool(name, arguments)

            if result.get("success"):

                if name == "find_files":

                    self.last_files = result.get("files", [])

                elif name in {"open_file", "read_document"}:

                    self.selected_file = arguments.get("file_id")

            return {
                "tool": name,
                "arguments": arguments,
                "result": result
            }

        except Exception as error:

            return {
                "tool": name,
                "result": {
                    "success": False,
                    "error": str(error)
                }
            }

    def execute(self, actions):

        if not isinstance(actions, list):
            raise ValueError("Invalid action plan.")

        if len(actions) > 6:
            raise ValueError("Action limit exceeded.")

        if not all(isinstance(a, dict) for a in actions):
            raise ValueError("Invalid action.")

        records = []

        for action in actions:

            record = self.run_action(action)
            records.append(record)

            success = record["result"].get("success", False)

            print(
                "[EXECUTION]",
                record["tool"],
                "SUCCESS" if success else "FAILED"
            )

            if not success:
                break

        return records

    def execute_document(self, objective):

        operation = objective.get("operation")
        selection = objective.get("selection")
        query = objective.get("query", "")
        extension = objective.get("extension", "pdf")
        location = objective.get("location", "downloads")

        if operation not in {"find", "open", "read"}:
            raise ValueError("Unsupported document operation.")

        if selection not in {"latest", "named", "selected", "list"}:
            raise ValueError("Invalid document selection.")

        records = []

        if selection == "selected" and operation != "find":

            if not self.selected_file:
                raise ValueError("Please select a document first.")

            file_id = self.selected_file

        else:

            if selection == "named" and not query.strip():
                raise ValueError("Document name is missing.")

            limit = 1 if selection == "latest" else 20

            if operation == "find":
                limit = objective.get("limit", 10)

            search = self.run_action({
                "tool": "find_files",
                "arguments": {
                    "query": query if selection == "named" else "",
                    "extension": extension,
                    "location": location,
                    "limit": limit
                }
            })

            records.append(search)

            result = search["result"]

            if not result.get("success"):
                return records

            if operation == "find":
                return records

            files = result.get("files", [])

            if result.get("search_truncated"):
                raise ValueError(
                    "Search was incomplete. Please narrow the location."
                )

            if not files:
                raise ValueError("No matching document found.")

            if selection == "latest":

                file_id = files[0]["file_id"]

            elif selection == "named":

                exact = [
                    f for f in files
                    if f["name"].lower() == query.lower()
                ]

                if len(exact) == 1:
                    file_id = exact[0]["file_id"]

                elif len(files) == 1:
                    file_id = files[0]["file_id"]

                else:
                    raise ValueError(
                        "Multiple documents matched. Please specify one."
                    )

            else:
                raise ValueError("Please specify which document.")

        if operation == "open":

            action = {
                "tool": "open_file",
                "arguments": {
                    "file_id": file_id
                }
            }

        else:

            action = {
                "tool": "read_document",
                "arguments": {
                    "file_id": file_id,
                    "start_page": objective.get("start_page", 1),
                    "max_pages": objective.get("max_pages", 1)
                }
            }

        records.extend(self.execute([action]))

        return records
