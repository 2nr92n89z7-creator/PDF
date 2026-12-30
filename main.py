"""PDF Precision Hybrid: simple PDF-to-Word desktop UI."""
from pathlib import Path
import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from converter import convert_pdf_to_word, ConversionError


def main():
    window = tk.Tk()
    window.title('PDF Precision Hybrid | PDF to Word')
    window.geometry('680x340')
    root = ttk.Frame(window, padding=20)
    root.pack(fill='both', expand=True)
    ttk.Label(root, text='PDF Precision Hybrid', font=('Arial', 18, 'bold')).pack(anchor='e')
    ttk.Label(root, text='PDF דיגיטלי → Word עריך | קובץ המקור נשאר ללא שינוי').pack(anchor='e', pady=8)
    selected = tk.StringVar()
    row = ttk.Frame(root)
    row.pack(fill='x', pady=12)
    ttk.Entry(row, textvariable=selected).pack(side='left', fill='x', expand=True)
    ttk.Button(row, text='בחר PDF', command=lambda: selected.set(
        filedialog.askopenfilename(filetypes=[('PDF', '*.pdf')]) or selected.get())).pack(side='right', padx=5)
    status = tk.StringVar(value='מוכן. בחר קובץ PDF דיגיטלי.')
    ttk.Label(root, textvariable=status, wraplength=610).pack(anchor='e', pady=10)
    def convert():
        src = Path(selected.get())
        if not src.is_file():
            messagebox.showerror('שגיאה', 'בחר קובץ PDF קיים.')
            return
        dest = filedialog.asksaveasfilename(defaultextension='.docx',
            initialfile=src.stem + '_editable.docx', filetypes=[('Word', '*.docx')])
        if not dest:
            return
        try:
            report = convert_pdf_to_word(src, dest)
        except ConversionError as exc:
            status.set(str(exc))
            messagebox.showerror('לא ניתן להמיר', str(exc))
            return
        status.set(f'נוצר DOCX: {report.paragraphs} פסקאות, {report.pages} עמודים.')
        if messagebox.askyesno('ההמרה הושלמה', 'הקובץ נוצר. לפתוח אותו ב-Word?'):
            try:
                os.startfile(str(report.output))  # Windows file association
            except (OSError, AttributeError) as exc:
                messagebox.showwarning('פתיחה', f'הקובץ נשמר, אך לא נפתח: {exc}')
    ttk.Button(root, text='המר ל-Word', command=convert).pack(pady=12)
    ttk.Label(root, text='OCR, טבלאות ממוזגות, תמונות ושחזור פריסה מדויקת: בשלבי פיתוח עתידיים.', wraplength=620).pack(anchor='e')
    window.mainloop()

if __name__ == '__main__':
    main()
