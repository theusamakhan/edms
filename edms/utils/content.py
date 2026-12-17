"""Text extraction (document parsing) and OCR."""

import email
import io
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from email import policy

import frappe
from frappe.utils import cint

from edms.utils.files import get_file_content


def extract_document_file(document_file):
	"""Background job: extract the text of a DMS Document File."""
	df = frappe.get_doc("DMS Document File", document_file)
	settings = frappe.get_cached_doc("DMS Settings")
	if df.is_latest:
		frappe.db.set_value("DMS Document", df.document, "ocr_status", "Processing", update_modified=False)
		frappe.db.commit()
	try:
		content = get_file_content(df)
		text = extract_text(content, df.mimetype or "", df.filename or "", settings)
		text = clean_text(text)[: cint(settings.max_content_length) or 1000000]
		df.db_set("content", text, update_modified=False)
		if df.is_latest:
			doc = frappe.get_doc("DMS Document", df.document)
			doc.db_set({"content": text, "ocr_status": "Done" if text.strip() else "No Text"}, update_modified=False)
			# refresh global search with the new content
			try:
				from frappe.utils.global_search import update_global_search

				update_global_search(doc)
			except Exception:
				pass
	except Exception:
		frappe.log_error(title=f"EDMS text extraction failed: {document_file}")
		if df.is_latest:
			frappe.db.set_value("DMS Document", df.document, "ocr_status", "Failed", update_modified=False)


def clean_text(text):
	text = (text or "").replace("\x00", "")
	text = re.sub(r"[ \t]+\n", "\n", text)
	return re.sub(r"\n{3,}", "\n\n", text).strip()


def extract_text(content, mimetype, filename, settings=None):
	settings = settings or frappe.get_cached_doc("DMS Settings")
	ocr = cint(settings.enable_tesseract_ocr)
	lang = settings.ocr_language or "eng"
	ext = os.path.splitext(filename)[1].lower()

	if mimetype == "application/pdf" or ext == ".pdf":
		text = pdf_text(content)
		if ocr and len(text.strip()) < 20:
			text = ocr_pdf(content, lang) or text
		return text
	if mimetype.startswith("image/"):
		return ocr_image(content, lang) if ocr else ""
	if ext in (".docx", ".docm", ".dotx"):
		return office_xml_text(content, ["word/document.xml"])
	if ext == ".pptx":
		return office_xml_text(content, prefix="ppt/slides/slide")
	if ext in (".odt", ".ods", ".odp"):
		return office_xml_text(content, ["content.xml"])
	if ext in (".xlsx", ".xlsm"):
		return xlsx_text(content)
	if ext == ".eml" or mimetype == "message/rfc822":
		return eml_text(content)
	if ext == ".msg":
		return msg_text(content)
	if mimetype.startswith("text/") or ext in (".txt", ".csv", ".md", ".json", ".xml", ".log", ".html", ".htm"):
		text = decode(content)
		if ext in (".html", ".htm") or mimetype == "text/html":
			text = strip_tags(text)
		return text
	return ""


def decode(content):
	for enc in ("utf-8", "utf-16", "cp1252", "latin-1"):
		try:
			return content.decode(enc)
		except Exception:
			continue
	return ""


def strip_tags(html):
	html = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", html)
	html = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</tr>", "\n", html)
	return re.sub(r"<[^>]+>", " ", html)


def pdf_text(content):
	try:
		from pypdf import PdfReader

		reader = PdfReader(io.BytesIO(content))
		return "\n\n".join((page.extract_text() or "") for page in reader.pages)
	except Exception:
		try:
			from pdfminer.high_level import extract_text

			return extract_text(io.BytesIO(content))
		except Exception:
			return ""


def office_xml_text(content, members=None, prefix=None):
	out = []
	try:
		with zipfile.ZipFile(io.BytesIO(content)) as zf:
			names = members or sorted(n for n in zf.namelist() if n.startswith(prefix) and n.endswith(".xml"))
			for name in names:
				if name in zf.namelist():
					xml = zf.read(name).decode("utf-8", "ignore")
					xml = re.sub(r"</w:p>|</a:p>|</text:p>", "\n", xml)
					out.append(re.sub(r"<[^>]+>", "", xml))
	except Exception:
		return ""
	return "\n".join(out)


def xlsx_text(content):
	try:
		from openpyxl import load_workbook

		wb = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
		lines = []
		for ws in wb.worksheets:
			lines.append(f"# {ws.title}")
			for row in ws.iter_rows(values_only=True):
				vals = [str(v) for v in row if v is not None]
				if vals:
					lines.append("\t".join(vals))
		return "\n".join(lines)
	except Exception:
		return ""


def eml_text(content):
	try:
		msg = email.message_from_bytes(content, policy=policy.default)
		header = "\n".join(f"{h}: {msg.get(h, '')}" for h in ("From", "To", "Cc", "Date", "Subject"))
		body = msg.get_body(preferencelist=("plain", "html"))
		text = body.get_content() if body else ""
		if body and body.get_content_type() == "text/html":
			text = strip_tags(text)
		return header + "\n\n" + text
	except Exception:
		return decode(content)


def msg_text(content):
	try:
		import extract_msg  # optional dependency

		msg = extract_msg.Message(io.BytesIO(content))
		return f"From: {msg.sender}\nTo: {msg.to}\nDate: {msg.date}\nSubject: {msg.subject}\n\n{msg.body or ''}"
	except Exception:
		# fall back to printable strings inside the OLE container
		text = content.decode("utf-16-le", "ignore")
		return " ".join(re.findall(r"[\w@.,:;/\-() ]{6,}", text))[:20000]


# ---------------------------------------------------------------- OCR
def tesseract_available():
	return bool(shutil.which("tesseract"))


def ocr_image(content, lang="eng"):
	if not tesseract_available():
		return ""
	try:
		import pytesseract
		from PIL import Image, ImageSequence

		with Image.open(io.BytesIO(content)) as img:
			return "\n\n".join(
				pytesseract.image_to_string(frame.convert("RGB"), lang=lang) for frame in ImageSequence.Iterator(img)
			)
	except ImportError:
		return _ocr_cli(content, lang, ".png")
	except Exception:
		frappe.log_error(title="EDMS OCR failed")
		return ""


def ocr_pdf(content, lang="eng"):
	if not tesseract_available():
		return ""
	images = []
	try:
		import pypdfium2 as pdfium

		pdf = pdfium.PdfDocument(io.BytesIO(content))
		for i in range(len(pdf)):
			images.append(pdf[i].render(scale=2).to_pil())
	except Exception:
		if shutil.which("pdftoppm"):
			with tempfile.TemporaryDirectory() as tmp:
				src = os.path.join(tmp, "in.pdf")
				with open(src, "wb") as f:
					f.write(content)
				subprocess.run(["pdftoppm", "-r", "200", "-png", src, os.path.join(tmp, "p")], check=False, timeout=600)
				from PIL import Image

				for name in sorted(os.listdir(tmp)):
					if name.endswith(".png"):
						images.append(Image.open(os.path.join(tmp, name)).copy())
	out = []
	for img in images:
		buf = io.BytesIO()
		img.save(buf, format="PNG")
		out.append(ocr_image(buf.getvalue(), lang))
	return "\n\n".join(out)


def _ocr_cli(content, lang, suffix):
	with tempfile.TemporaryDirectory() as tmp:
		src = os.path.join(tmp, "in" + suffix)
		with open(src, "wb") as f:
			f.write(content)
		res = subprocess.run(["tesseract", src, "stdout", "-l", lang], capture_output=True, timeout=600)
		return res.stdout.decode("utf-8", "ignore")
