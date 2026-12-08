import pdfplumber

from read_pdf import PDF

page_number = 1
row_number = 2  # 표 제목 행은 0번, 종이팩 행은 2번입니다.
with pdfplumber.open(PDF) as pdf:
    page = pdf.pages[page_number - 1]
    row = page.extract_table()[row_number]

# 품목과 배출요령을 한 덩어리로 묶습니다.
chunk_text = " ".join(" ".join(cell.split()) for cell in row if cell)

print(f"청크 {page_number}:{row_number} · PDF {page_number}쪽")
print(f"품목별 배출 | {chunk_text}")
