
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from pathlib import Path

from scanner.file_classifier import classify_file
from duplicates.duplicate_detector import find_duplicates
from duplicates.quarantine import (
    quarantine_duplicates,
    restore_duplicates
)
from organizer.file_organizer import (
    organize_files,
    undo_organization
)
from database.database_manager import (
    initialize_database,
    save_scan_history,
    get_scan_history
)

from reports.csv_report import export_scan_report
class SmartFileOrganizer:

    def __init__(self, root):

        self.root = root
        self.root.title("Smart File Organizer & Duplicate Detector")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.configure(bg="#f1f5f9")

        initialize_database()

        # Application variables
        self.selected_folder = ""
        self.scanned_files = []
        self.duplicate_files = []
        self.scanned_folder_count = 0
        self.scan_errors = []

        # Operation histories
        self.move_history = []
        self.deleted_duplicate_history = []

        # Dashboard and statistics
        self.stat_labels = {}
        self.category_counts = {}
        self.total_storage = 0

        # Main layout
        self.create_sidebar()

        self.main_content = tk.Frame(
            self.root,
            bg="#f1f5f9"
        )
        self.main_content.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.show_dashboard()

    # --------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------

    def create_sidebar(self):

        self.sidebar = tk.Frame(
            self.root,
            bg="#0f172a",
            width=230
        )
        self.sidebar.pack(
            side="left",
            fill="y"
        )
        self.sidebar.pack_propagate(False)

        app_title = tk.Label(
            self.sidebar,
            text="SMART FILE\nORGANIZER",
            font=("Arial", 17, "bold"),
            bg="#0f172a",
            fg="white",
            justify="center"
        )
        app_title.pack(pady=30)

        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Duplicate Files", self.show_duplicates),
            ("Organize Files", self.organize_selected_files),
            ("Undo Organization", self.undo_selected_organization),
            ("Delete Duplicates", self.delete_duplicates),
            ("Restore Deleted Duplicates", self.restore_deleted_duplicates),
            ("Scan History", self.show_scan_history),
            ("File Statistics", self.show_statistics),
            ("Export CSV Report", self.export_csv_report),
        ]

        for button_text, command in buttons:

            button = tk.Button(
                self.sidebar,
                text=button_text,
                font=("Arial", 10),
                bg="#1e293b",
                fg="white",
                activebackground="#334155",
                activeforeground="white",
                relief="flat",
                command=command,
                cursor="hand2"
            )

            button.pack(
                fill="x",
                padx=12,
                pady=5,
                ipady=8
            )

    # --------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------

    def show_dashboard(self):

        for widget in self.main_content.winfo_children():
            widget.destroy()

        self.stat_labels = {}

        title = tk.Label(
            self.main_content,
            text="Dashboard",
            font=("Arial", 25, "bold"),
            bg="#f1f5f9",
            fg="#0f172a"
        )
        title.pack(anchor="w", padx=25, pady=(25, 15))

        self.folder_label = tk.Label(
            self.main_content,
            text=(
                f"Selected Folder: {self.selected_folder}"
                if self.selected_folder
                else "No folder selected"
            ),
            font=("Arial", 11),
            bg="#f1f5f9",
            fg="#475569",
            wraplength=750,
            justify="left"
        )
        self.folder_label.pack(anchor="w", padx=25, pady=5)

        select_button = tk.Button(
            self.main_content,
            text="Select Folder and Scan",
            font=("Arial", 11, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            command=self.select_folder,
            cursor="hand2"
        )
        select_button.pack(
            anchor="w",
            padx=25,
            pady=15,
            ipadx=15,
            ipady=8
        )

        self.scan_status_label = tk.Label(
            self.main_content,
            text="Ready to scan",
            font=("Arial", 11),
            bg="#f1f5f9",
            fg="#15803d"
        )
        self.scan_status_label.pack(
            anchor="w",
            padx=25,
            pady=5
        )

        cards_frame = tk.Frame(
            self.main_content,
            bg="#f1f5f9"
        )
        cards_frame.pack(
            fill="x",
            padx=20,
            pady=25
        )

        self.create_stat_card(
            cards_frame,
            "Total Files",
            len(self.scanned_files),
            0
        )

        duplicate_count = sum(
            len(group["files"]) - 1
            for group in self.duplicate_files
        )

        self.create_stat_card(
            cards_frame,
            "Duplicates Found",
            duplicate_count,
            1
        )

        self.create_stat_card(
            cards_frame,
            "Folders Scanned",
            self.scanned_folder_count,
            2
        )

        storage_label = tk.Label(
            self.main_content,
            text=f"Total Storage Used: {self.format_storage(self.total_storage)}",
            font=("Arial", 15, "bold"),
            bg="#f1f5f9",
            fg="#2563eb"
        )
        storage_label.pack(anchor="w", padx=30, pady=10)

    # --------------------------------------------------
    # DASHBOARD STATISTICS CARDS
    # --------------------------------------------------

    def create_stat_card(self, parent, title, value, column):

        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#cbd5e1",
            highlightthickness=1
        )

        card.grid(
            row=0,
            column=column,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        parent.grid_columnconfigure(
            column,
            weight=1
        )

        title_label = tk.Label(
            card,
            text=title,
            font=("Arial", 11),
            bg="white",
            fg="#64748b"
        )
        title_label.pack(pady=(20, 8))

        value_label = tk.Label(
            card,
            text=str(value),
            font=("Arial", 24, "bold"),
            bg="white",
            fg="#2563eb"
        )
        value_label.pack(pady=(5, 20))

        self.stat_labels[title] = value_label

    # --------------------------------------------------
    # UPDATE DASHBOARD STATISTICS
    # --------------------------------------------------

    def update_dashboard_stats(self):

        if "Total Files" in self.stat_labels:
            self.stat_labels["Total Files"].config(
                text=str(len(self.scanned_files))
            )

        duplicate_count = sum(
            len(group["files"]) - 1
            for group in self.duplicate_files
        )

        if "Duplicates Found" in self.stat_labels:
            self.stat_labels["Duplicates Found"].config(
                text=str(duplicate_count)
            )

        if "Folders Scanned" in self.stat_labels:
            self.stat_labels["Folders Scanned"].config(
                text=str(self.scanned_folder_count)
            )

    # --------------------------------------------------
    # SELECT FOLDER
    # --------------------------------------------------

    def select_folder(self):

        folder = filedialog.askdirectory(
            title="Select Folder to Scan"
        )

        if folder:

            self.selected_folder = folder

            if hasattr(self, "folder_label"):
                self.folder_label.config(
                    text=f"Selected Folder: {folder}"
                )

            self.scan_files()

    # --------------------------------------------------
    # SCAN FILES
    # --------------------------------------------------

    def scan_files(self):

        if not self.selected_folder:
            messagebox.showwarning(
                "Warning",
                "Please select a folder first."
            )
            return

        self.scanned_files = []
        self.duplicate_files = []
        self.scanned_folder_count = 0
        self.scan_errors = []
        self.category_counts = {}
        self.total_storage = 0

        self.scan_status_label.config(
            text="Scanning folder..."
        )
        self.root.update_idletasks()

        for root, dirs, files in os.walk(
            self.selected_folder,
            onerror=lambda error: self.scan_errors.append(str(error))
        ):

            # Skip the quarantine folder
            dirs[:] = [
                folder for folder in dirs
                if folder != "Deleted_Duplicates"
            ]

            self.scanned_folder_count += 1

            for filename in files:

                file_path = Path(root) / filename

                try:

                    file_info = file_path.stat()

                    file_data = {
                        "name": file_path.name,
                        "path": str(file_path),
                        "extension": file_path.suffix.lower(),
                        "size": file_info.st_size,
                        "category": classify_file(
                            file_path.suffix.lower()
                        )
                    }

                    self.scanned_files.append(file_data)

                except OSError as error:
                    self.scan_errors.append(str(error))

        # Find duplicate files
        self.duplicate_files = find_duplicates(
            self.scanned_files
        )

        duplicate_count = sum(
            len(group["files"]) - 1
            for group in self.duplicate_files
        )

        # Calculate category counts and total storage
        self.category_counts = {}
        self.total_storage = 0

        for file_data in self.scanned_files:

            category = file_data["category"]

            if category not in self.category_counts:
                self.category_counts[category] = 0

            self.category_counts[category] += 1
            self.total_storage += file_data["size"]

        # Save scan history in SQLite
        save_scan_history(
            folder_path=self.selected_folder,
            total_files=len(self.scanned_files),
            total_folders=self.scanned_folder_count,
            duplicate_count=duplicate_count,
            category_counts=self.category_counts
        )

        # Update dashboard
        self.update_dashboard_stats()

        self.scan_status_label.config(
            text=f"Scan completed! {len(self.scanned_files)} files found."
        )

        message = (
            f"Files Found: {len(self.scanned_files)}\n"
            f"Folders Scanned: {self.scanned_folder_count}\n"
            f"Duplicate Copies: {duplicate_count}\n"
            f"Total Storage: {self.format_storage(self.total_storage)}\n"
            f"Scanning Errors: {len(self.scan_errors)}"
        )

        messagebox.showinfo(
            "Scan Completed",
            message
        )

        for error in self.scan_errors:
            print(error)

    # --------------------------------------------------
    # DISPLAY DUPLICATE FILES
    # --------------------------------------------------

    def show_duplicates(self):

        for widget in self.main_content.winfo_children():
            widget.destroy()

        title = tk.Label(
            self.main_content,
            text="Duplicate Files",
            font=("Arial", 22, "bold"),
            bg="#f1f5f9",
            fg="#0f172a"
        )
        title.pack(anchor="w", padx=20, pady=20)

        columns = (
            "Name",
            "Category",
            "Size",
            "Path"
        )

        tree = ttk.Treeview(
            self.main_content,
            columns=columns,
            show="headings"
        )

        for column in columns:
            tree.heading(column, text=column)

        tree.column("Name", width=180)
        tree.column("Category", width=120)
        tree.column("Size", width=100)
        tree.column("Path", width=400)

        tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        if not self.duplicate_files:
            tree.insert(
                "",
                "end",
                values=("No duplicates found", "", "", "")
            )
            return

        for group in self.duplicate_files:

            duplicate_copies = group["files"][1:]

            for file_data in duplicate_copies:

                tree.insert(
                    "",
                    "end",
                    values=(
                        file_data["name"],
                        file_data["category"],
                        self.format_storage(file_data["size"]),
                        file_data["path"]
                    )
                )

    # --------------------------------------------------
    # ORGANIZE FILES
    # --------------------------------------------------

    def organize_selected_files(self):

        if not self.scanned_files:
            messagebox.showwarning(
                "Warning",
                "Please scan a folder before organizing files."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Organization",
            "Do you want to organize files into category folders?"
        )

        if not confirm:
            return

        organized_count, errors, new_history = organize_files(
            self.scanned_files,
            self.selected_folder
        )

        self.move_history.extend(new_history)

        self.scanned_files = []
        self.duplicate_files = []
        self.scanned_folder_count = 0
        self.category_counts = {}
        self.total_storage = 0

        self.update_dashboard_stats()

        self.scan_status_label.config(
            text=f"{organized_count} files organized successfully."
        )

        message = (
            f"Files Organized: {organized_count}\n"
            f"Errors: {len(errors)}"
        )

        for error in errors:
            print(error)

        messagebox.showinfo(
            "Organization Completed",
            message
        )

    # --------------------------------------------------
    # UNDO FILE ORGANIZATION
    # --------------------------------------------------

    def undo_selected_organization(self):

        if not self.move_history:
            messagebox.showinfo(
                "Undo Organization",
                "There are no file movements to undo."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Undo",
            "Do you want to restore organized files "
            "to their original locations?"
        )

        if not confirm:
            return

        restored_count, errors, remaining_history = undo_organization(
            self.move_history
        )

        self.move_history = remaining_history

        self.scanned_files = []
        self.duplicate_files = []
        self.scanned_folder_count = 0
        self.category_counts = {}
        self.total_storage = 0

        self.update_dashboard_stats()

        self.scan_status_label.config(
            text="Undo operation completed!"
        )

        message = (
            f"Files Restored: {restored_count}\n"
            f"Errors: {len(errors)}"
        )

        for error in errors:
            print(error)

        messagebox.showinfo(
            "Undo Completed",
            message
        )

    # --------------------------------------------------
    # SAFE DUPLICATE REMOVAL
    # --------------------------------------------------

    def delete_duplicates(self):

        if not self.duplicate_files:
            messagebox.showinfo(
                "No Duplicates",
                "No duplicate files found. Scan a folder first."
            )
            return

        duplicate_count = sum(
            len(group["files"]) - 1
            for group in self.duplicate_files
        )

        confirm = messagebox.askyesno(
            "Confirm Duplicate Removal",
            f"{duplicate_count} duplicate copies will be moved "
            f"to the Deleted_Duplicates folder.\n\n"
            "Original files will be kept.\n\n"
            "Do you want to continue?"
        )

        if not confirm:
            return

        moved_count, errors, new_history = quarantine_duplicates(
            self.duplicate_files,
            self.selected_folder
        )

        self.deleted_duplicate_history.extend(new_history)

        self.scanned_files = []
        self.duplicate_files = []
        self.scanned_folder_count = 0
        self.category_counts = {}
        self.total_storage = 0

        self.update_dashboard_stats()

        self.scan_status_label.config(
            text=f"{moved_count} duplicate files moved to quarantine."
        )

        message = (
            f"Duplicate Copies Moved: {moved_count}\n"
            f"Errors: {len(errors)}\n\n"
            "Files are stored in the Deleted_Duplicates folder."
        )

        for error in errors:
            print(error)

        messagebox.showinfo(
            "Duplicate Removal Completed",
            message
        )

    # --------------------------------------------------
    # RESTORE DELETED DUPLICATES
    # --------------------------------------------------

    def restore_deleted_duplicates(self):

        if not self.deleted_duplicate_history:
            messagebox.showinfo(
                "Nothing to Restore",
                "There are no duplicate files available to restore."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Restore",
            "Do you want to restore duplicate files "
            "to their original locations?"
        )

        if not confirm:
            return

        restored_count, errors, remaining_history = restore_duplicates(
            self.deleted_duplicate_history
        )

        self.deleted_duplicate_history = remaining_history

        self.scanned_files = []
        self.duplicate_files = []
        self.scanned_folder_count = 0
        self.category_counts = {}
        self.total_storage = 0

        self.update_dashboard_stats()

        self.scan_status_label.config(
            text=f"{restored_count} duplicate files restored."
        )

        message = (
            f"Files Restored: {restored_count}\n"
            f"Errors: {len(errors)}"
        )

        for error in errors:
            print(error)

        messagebox.showinfo(
            "Restore Completed",
            message
        )

    # --------------------------------------------------
    # SQLITE SCAN HISTORY
    # --------------------------------------------------

    def show_scan_history(self):

        for widget in self.main_content.winfo_children():
            widget.destroy()

        title = tk.Label(
            self.main_content,
            text="Scan History",
            font=("Arial", 22, "bold"),
            bg="#f1f5f9",
            fg="#0f172a"
        )
        title.pack(
            anchor="w",
            padx=20,
            pady=20
        )

        columns = (
            "ID",
            "Folder",
            "Date",
            "Files",
            "Folders",
            "Duplicates"
        )

        tree = ttk.Treeview(
            self.main_content,
            columns=columns,
            show="headings"
        )

        for column in columns:
            tree.heading(column, text=column)

        tree.column("ID", width=50)
        tree.column("Folder", width=300)
        tree.column("Date", width=160)
        tree.column("Files", width=90)
        tree.column("Folders", width=90)
        tree.column("Duplicates", width=100)

        tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        records = get_scan_history()

        if not records:
            tree.insert(
                "",
                "end",
                values=("", "No scan history available", "", "", "", "")
            )
            return

        for record in records:

            tree.insert(
                "",
                "end",
                values=(
                    record[0],
                    record[1],
                    record[2],
                    record[3],
                    record[4],
                    record[5]
                )
            )

    # --------------------------------------------------
    # STORAGE FORMATTING
    # --------------------------------------------------

    def format_storage(self, size):

        if size < 1024:
            return f"{size} B"

        elif size < 1024 ** 2:
            return f"{size / 1024:.2f} KB"

        elif size < 1024 ** 3:
            return f"{size / (1024 ** 2):.2f} MB"

        else:
            return f"{size / (1024 ** 3):.2f} GB"

    # --------------------------------------------------
    # FILE STATISTICS
    # --------------------------------------------------

    def show_statistics(self):

        for widget in self.main_content.winfo_children():
            widget.destroy()

        title = tk.Label(
            self.main_content,
            text="File Statistics",
            font=("Arial", 22, "bold"),
            bg="#f1f5f9",
            fg="#0f172a"
        )
        title.pack(anchor="w", padx=20, pady=20)

        if not self.scanned_files:
            tk.Label(
                self.main_content,
                text="Please scan a folder to view statistics.",
                font=("Arial", 12),
                bg="#f1f5f9"
            ).pack(pady=30)
            return

        summary = tk.Label(
            self.main_content,
            text=(
                f"Total Storage Used: "
                f"{self.format_storage(self.total_storage)}"
            ),
            font=("Arial", 16, "bold"),
            bg="#f1f5f9",
            fg="#2563eb"
        )
        summary.pack(anchor="w", padx=25, pady=15)

        table = ttk.Treeview(
            self.main_content,
            columns=("Category", "Files"),
            show="headings"
        )

        table.heading("Category", text="File Category")
        table.heading("Files", text="Number of Files")

        table.column("Category", width=250)
        table.column("Files", width=150)

        table.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        for category, count in self.category_counts.items():

            table.insert(
                "",
                "end",
                values=(category, count)
            )

    def export_csv_report(self):
        print("Export CSV button clicked")

        if not self.scanned_files:
            messagebox.showwarning(
            "No Data",
            "Please scan a folder before exporting the report."
        )
            return

        output_folder = filedialog.askdirectory(
        title="Select Folder to Save CSV Report"
    )

        if not output_folder:
            print("No output folder selected")
            return

        report_path, error = export_scan_report(
        self.scanned_files,
        output_folder
    )

        if error:
            messagebox.showerror("Export Failed", error)
            return

        messagebox.showinfo(
        "Export Successful",
        f"CSV report created successfully!\n\n{report_path}"
    )
# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()

    app = SmartFileOrganizer(root)

    root.mainloop()
