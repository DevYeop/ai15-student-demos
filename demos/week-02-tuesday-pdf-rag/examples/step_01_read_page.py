import pdfplumber

from read_pdf import PDF

page_number = 8  # PDF 뷰어에서 확인할 쪽을 고릅니다.
with pdfplumber.open(PDF) as pdf:
    # PDF는 1쪽부터, Python 목록은 0번부터 셉니다.
    text = pdf.pages[page_number - 1].extract_text() or ""
    print(f"전체 {len(pdf.pages)}쪽 중 {page_number}쪽 · {len(text)}자")

print("\n".join(text.splitlines()[:8]))  # 한 쪽에서 뽑은 텍스트의 앞 8줄을 펼칩니다.
