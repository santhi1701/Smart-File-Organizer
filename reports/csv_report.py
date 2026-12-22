
import csv
from pathlib import Path
from datetime import datetime


def export_scan_report(files, output_folder):
    """
    Export scanned file information into a CSV report.
    """

    if not files:
        return None, "No scanned files available."

    try:
        output_path = Path(output_folder)

        output_path.mkdir(
            parents=True,
            exist_ok=True
        )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        report_name = f"scan_report_{timestamp}.csv"

        report_path = output_path / report_name

        with open(
            report_path,
            mode="w",
            newline="",
            encoding="utf-8-sig"
        ) as csv_file:

            fieldnames = [
                "File Name",
                "File Path",
                "Extension",
                "Category",
                "Size (Bytes)",
                "Size (KB)"
            ]

            writer = csv.DictWriter(
                csv_file,
                fieldnames=fieldnames
            )

            writer.writeheader()

            for file_data in files:

                writer.writerow({
                    "File Name": file_data["name"],
                    "File Path": file_data["path"],
                    "Extension": file_data["extension"],
                    "Category": file_data["category"],
                    "Size (Bytes)": file_data["size"],
                    "Size (KB)": round(
                        file_data["size"] / 1024, 2
                    )
                })

        return str(report_path), None

    except (OSError, csv.Error, KeyError) as error:
        return None, str(error)
