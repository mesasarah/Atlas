import csv
import io
import statistics

from app.tools.base import BaseTool, ToolResult


class CsvAnalyzeTool(BaseTool):
    key = "csv_analyze"
    name = "CSV Analyzer"
    description = "Parses CSV text and returns column names, row count, and basic numeric stats per column."
    dangerous = False
    input_schema = {
        "type": "object",
        "properties": {"csv_text": {"type": "string"}},
        "required": ["csv_text"],
    }

    async def run(self, params: dict) -> ToolResult:
        csv_text = params.get("csv_text", "")
        if not csv_text:
            return ToolResult(False, error="No csv_text provided")

        try:
            reader = csv.DictReader(io.StringIO(csv_text))
            rows = list(reader)
            columns = reader.fieldnames or []

            stats = {}
            for col in columns:
                values = []
                for row in rows:
                    try:
                        values.append(float(row[col]))
                    except (ValueError, TypeError):
                        continue
                if values:
                    stats[col] = {
                        "count": len(values),
                        "mean": round(statistics.mean(values), 4),
                        "min": min(values),
                        "max": max(values),
                    }

            return ToolResult(
                True,
                output={"row_count": len(rows), "columns": columns, "numeric_stats": stats},
            )
        except Exception as e:
            return ToolResult(False, error=str(e))
