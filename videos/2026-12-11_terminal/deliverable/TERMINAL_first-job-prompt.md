# The first job: rename and sort a folder of invoices (keyword TERMINAL)

Open Claude Code inside the folder that holds the PDFs (see the install sheet), paste this
as one message, press Enter, and say yes when it asks to run or change files.

```
Look at every PDF in this folder. Read the text inside each one and find the supplier name,
the invoice date and the total due. Rename each file to YYYY-MM-DD_supplier_total.pdf
(lowercase supplier, spaces as dashes, total with two decimals, e.g.
2026-10-04_harbour-print_212.50.pdf). Then move each file into a folder named after its
month, like 2026-10/. Make a file called index.csv with one line per invoice: new name,
supplier, date, total. If you cannot read a file, leave it where it is and list it at the
end. Do not change the contents of any PDF.
```

What you get: the same folder, every file named by date, supplier and amount, sorted into
month folders, one spreadsheet-ready index, and a short list of anything it could not read.

Run it again next month: drop the new PDFs in and paste the same message.

Safe by design: it only reads and renames files on your own computer. Nothing is uploaded
anywhere except the text of the invoices to Claude, so do not run it on documents you
would not paste into a chat (passports, medical letters, bank details).
